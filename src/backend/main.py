#!/usr/bin/env python3
"""
Main CLI entry point for Inbox Whisperer backend.

This module provides the command-line interface for running the email digest
generation pipeline, including email fetching, classification, summarization,
and optional notification/archiving features.
"""

import sys
import argparse
import logging
from pathlib import Path
from typing import Optional
import time

from .config import load_config, AppConfig
from .email_fetcher import EmailFetcher, EmailFetcherError
from .llm_classifier import LLMClassifier, group_emails_by_category
from .summarizer import Summarizer
from .digest_generator import DigestGenerator, DigestGeneratorError
from .notification_service import NotificationService
from .archive_service import ArchiveService
from .models import ProcessedEmail
from .security import initialize_auditor


# Configure logging
def setup_logging(verbose: bool = False) -> None:
    """
    Configure logging for the application.
    
    Args:
        verbose: If True, set log level to DEBUG, otherwise INFO
    """
    log_level = logging.DEBUG if verbose else logging.INFO
    
    logging.basicConfig(
        level=log_level,
        format='[%(levelname)s] %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        prog='inbox-whisperer',
        description='Generate a clean, one-page TL;DR of all unread emails',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run with default config
  python -m src.backend.main
  
  # Run with custom config file
  python -m src.backend.main --config /path/to/config.yaml
  
  # Run with verbose output
  python -m src.backend.main --verbose
  
  # Dry run (fetch and classify but don't save or archive)
  python -m src.backend.main --dry-run
        """
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config/config.yaml',
        help='Path to configuration file (default: config/config.yaml)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose output with debug logging'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Fetch and classify emails but do not save digest or archive emails'
    )
    
    parser.add_argument(
        '--limit',
        type=int,
        default=None,
        help='Limit number of emails to process (most recent first). Example: --limit 50'
    )
    
    return parser.parse_args()


def main() -> int:
    """
    Main orchestration logic for the email digest pipeline.
    
    Returns:
        int: Exit code (0 for success, non-zero for error)
    """
    # Parse command-line arguments
    args = parse_arguments()
    
    # Setup logging
    setup_logging(verbose=args.verbose)
    logger = logging.getLogger(__name__)
    
    start_time = time.time()
    
    try:
        # Initialize security auditor for network operations logging
        initialize_auditor(log_file='logs/audit.log')
        logger.info("Security auditor initialized")
        
        # Step 1: Load configuration
        logger.info(f"Loading configuration from {args.config}")
        try:
            config = load_config(args.config)
        except FileNotFoundError as e:
            logger.error(str(e))
            return 1
        except ValueError as e:
            logger.error(str(e))
            return 1
        
        logger.info("Configuration loaded successfully")
        
        # Step 2: Fetch emails
        logger.info("Connecting to IMAP server...")
        fetcher = EmailFetcher(config.imap)
        
        try:
            fetcher.connect()
        except EmailFetcherError as e:
            logger.error(f"Failed to connect to IMAP server: {str(e)}")
            return 1
        
        logger.info("Fetching unread emails...")
        if args.limit:
            logger.info(f"Limiting to {args.limit} most recent emails")
        try:
            raw_emails = fetcher.fetch_unread_emails(limit=args.limit)
        except EmailFetcherError as e:
            logger.error(f"Failed to fetch emails: {str(e)}")
            fetcher.disconnect()
            return 1
        
        if not raw_emails:
            logger.info("No unread emails found. Nothing to process.")
            fetcher.disconnect()
            return 0
        
        logger.info(f"Found {len(raw_emails)} unread emails")
        
        # Step 3: Classify emails
        logger.info("Classifying emails...")
        classifier = LLMClassifier(
            api_key=config.llm.api_key,
            model=config.llm.model,
            temperature=config.llm.temperature,
            max_tokens=config.llm.max_tokens,
            base_url=config.llm.base_url
        )
        
        categories = classifier.classify_batch(raw_emails)
        logger.info(f"Classification complete")
        
        # Step 4: Summarize emails
        logger.info("Summarizing emails...")
        summarizer = Summarizer(
            api_key=config.llm.api_key,
            model=config.llm.model,
            temperature=config.llm.temperature,
            max_tokens=config.llm.max_tokens,
            base_url=config.llm.base_url
        )
        
        summaries = summarizer.summarize_batch(raw_emails)
        logger.info(f"Summarization complete")
        
        # Step 5: Create ProcessedEmail objects
        processed_emails = []
        for raw_email, category, summary in zip(raw_emails, categories, summaries):
            processed_email = ProcessedEmail(
                id=raw_email.id,
                sender=raw_email.sender,
                sender_name=raw_email.sender_name,
                subject=raw_email.subject,
                body=raw_email.body,
                date=raw_email.date,
                category=category,
                summary=summary
            )
            processed_emails.append(processed_email)
        
        # Step 6: Generate digest
        logger.info("Generating digest...")
        generator = DigestGenerator(output_dir=config.output.directory)
        
        try:
            digest = generator.generate_digest(processed_emails)
        except DigestGeneratorError as e:
            logger.error(f"Failed to generate digest: {str(e)}")
            fetcher.disconnect()
            return 1
        
        # Step 7: Save digest files (unless dry-run)
        if args.dry_run:
            logger.info("Dry run mode: Skipping file save and archive operations")
        else:
            try:
                json_path = generator.save_json(digest)
                logger.info(f"Saved digest to: {json_path}")
                
                md_path = generator.save_markdown(digest)
                logger.info(f"Saved digest to: {md_path}")
            except DigestGeneratorError as e:
                logger.error(f"Failed to save digest files: {str(e)}")
                fetcher.disconnect()
                return 1
            
            # Step 8: Send notification (if enabled)
            if config.telegram.enabled:
                logger.info("Sending Telegram notification...")
                notification_service = NotificationService(
                    bot_token=config.telegram.bot_token,
                    chat_id=config.telegram.chat_id
                )
                
                success = notification_service.send_digest_notification(digest)
                if success:
                    logger.info("Notification sent successfully")
                else:
                    logger.warning("Failed to send notification (see errors above)")
            
            # Step 9: Archive emails (if enabled)
            if config.auto_archive.enabled:
                logger.info("Archiving low-priority emails...")
                
                # Filter emails to archive based on configured categories
                emails_to_archive = [
                    email for email in processed_emails
                    if email.category in config.auto_archive.categories
                ]
                
                if emails_to_archive:
                    archive_service = ArchiveService(fetcher.connection)
                    email_ids = [email.id for email in emails_to_archive]
                    
                    try:
                        archived_count = archive_service.archive_emails(email_ids)
                        logger.info(f"Archived {archived_count} emails")
                    except Exception as e:
                        logger.warning(f"Archive operation encountered errors: {str(e)}")
                else:
                    logger.info("No emails to archive")
        
        # Disconnect from IMAP
        fetcher.disconnect()
        
        # Calculate elapsed time
        elapsed_time = time.time() - start_time
        
        # Success message
        logger.info(
            f"Done! Processed {len(processed_emails)} emails in {elapsed_time:.1f} seconds"
        )
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("\nOperation cancelled by user")
        return 130
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        if args.verbose:
            logger.exception("Full traceback:")
        return 1


if __name__ == '__main__':
    sys.exit(main())
