"""
Digest generation module for Inbox Whisperer backend.

This module provides functionality to generate email digests from processed emails,
including metadata calculation, category grouping, and file output in JSON and Markdown formats.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict

from .models import ProcessedEmail, Digest, CategoryStats
from .llm_classifier import group_emails_by_category
from .security import StorageSecurityValidator

logger = logging.getLogger(__name__)


class DigestGeneratorError(Exception):
    """Base exception for digest generator errors."""
    pass


class DigestGenerator:
    """
    Generator that creates structured email digests from processed emails.
    
    This class handles digest creation, metadata calculation, and file output
    in both JSON and Markdown formats.
    """
    
    def __init__(self, output_dir: str = "digest"):
        """
        Initialize DigestGenerator with output directory.
        
        Args:
            output_dir: Directory path for saving digest files (default: "digest")
        """
        # Validate that output directory is a local path
        self.output_dir = StorageSecurityValidator.validate_local_path(output_dir)
        logger.info(f"Initialized DigestGenerator with output directory: {self.output_dir}")
    
    def generate_digest(self, emails: List[ProcessedEmail]) -> Digest:
        """
        Create a Digest object from a list of processed emails.
        
        This method calculates all metadata including total count, urgent count,
        category statistics, and groups emails by category.
        
        Args:
            emails: List of processed emails with categories and summaries
            
        Returns:
            Digest: Complete digest object with all metadata
            
        Raises:
            DigestGeneratorError: If digest generation fails
        """
        try:
            logger.info(f"Generating digest from {len(emails)} emails")
            
            # Current timestamp
            timestamp = datetime.now()
            
            # Total email count
            total_emails = len(emails)
            
            # Count urgent emails
            urgent_count = sum(1 for email in emails if email.category == "Urgent")
            
            # Group emails by category
            emails_by_category = group_emails_by_category(emails)
            
            # Get list of categories present
            categories = sorted(emails_by_category.keys())
            
            # Calculate category statistics
            stats = self._calculate_category_stats(emails_by_category, total_emails)
            
            # Create Digest object
            digest = Digest(
                timestamp=timestamp,
                total_emails=total_emails,
                urgent_count=urgent_count,
                categories=categories,
                emails_by_category=emails_by_category,
                stats=stats
            )
            
            logger.info(
                f"Generated digest: {total_emails} emails, "
                f"{urgent_count} urgent, {len(categories)} categories"
            )
            
            return digest
            
        except Exception as e:
            error_msg = f"Failed to generate digest: {str(e)}"
            logger.error(error_msg)
            raise DigestGeneratorError(error_msg) from e
    
    def _calculate_category_stats(
        self, 
        emails_by_category: Dict[str, List[ProcessedEmail]], 
        total_emails: int
    ) -> List[CategoryStats]:
        """
        Calculate statistics for each category.
        
        Args:
            emails_by_category: Dictionary mapping categories to email lists
            total_emails: Total number of emails across all categories
            
        Returns:
            List of CategoryStats objects
        """
        stats = []
        
        for category in sorted(emails_by_category.keys()):
            count = len(emails_by_category[category])
            
            # Calculate percentage (handle division by zero)
            if total_emails > 0:
                percentage = round((count / total_emails) * 100, 1)
            else:
                percentage = 0.0
            
            stats.append(CategoryStats(
                category=category,
                count=count,
                percentage=percentage
            ))
        
        logger.debug(f"Calculated stats for {len(stats)} categories")
        return stats

    def save_json(self, digest: Digest, filename: str = None) -> str:
        """
        Save digest as a JSON file.
        
        Args:
            digest: Digest object to save
            filename: Optional custom filename (without extension).
                     If not provided, generates filename with timestamp.
            
        Returns:
            str: Path to the saved JSON file
            
        Raises:
            DigestGeneratorError: If file writing fails
        """
        try:
            # Create output directory if it doesn't exist
            self.output_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp if not provided
            if filename is None:
                timestamp_str = digest.timestamp.strftime("%Y%m%d_%H%M%S")
                filename = f"digest_{timestamp_str}"
            
            # Ensure .json extension
            if not filename.endswith('.json'):
                filename = f"{filename}.json"
            
            filepath = self.output_dir / filename
            
            # Validate write operation is to local filesystem
            validated_filepath = StorageSecurityValidator.validate_write_operation(
                str(filepath), 
                "JSON digest save"
            )
            
            # Convert digest to dict for JSON serialization
            digest_dict = digest.model_dump(mode='json')
            
            # Write JSON file
            with open(validated_filepath, 'w', encoding='utf-8') as f:
                json.dump(digest_dict, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"Saved digest to JSON: {validated_filepath}")
            return str(validated_filepath)
            
        except Exception as e:
            error_msg = f"Failed to save digest as JSON: {str(e)}"
            logger.error(error_msg)
            raise DigestGeneratorError(error_msg) from e
    
    def save_markdown(self, digest: Digest, filename: str = None) -> str:
        """
        Save digest as a formatted Markdown file.
        
        Args:
            digest: Digest object to save
            filename: Optional custom filename (without extension).
                     If not provided, generates filename with timestamp.
            
        Returns:
            str: Path to the saved Markdown file
            
        Raises:
            DigestGeneratorError: If file writing fails
        """
        try:
            # Create output directory if it doesn't exist
            self.output_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp if not provided
            if filename is None:
                timestamp_str = digest.timestamp.strftime("%Y%m%d_%H%M%S")
                filename = f"digest_{timestamp_str}"
            
            # Ensure .md extension
            if not filename.endswith('.md'):
                filename = f"{filename}.md"
            
            filepath = self.output_dir / filename
            
            # Validate write operation is to local filesystem
            validated_filepath = StorageSecurityValidator.validate_write_operation(
                str(filepath), 
                "Markdown digest save"
            )
            
            # Generate Markdown content
            markdown_content = self._format_digest_as_markdown(digest)
            
            # Write Markdown file
            with open(validated_filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            logger.info(f"Saved digest to Markdown: {validated_filepath}")
            return str(validated_filepath)
            
        except Exception as e:
            error_msg = f"Failed to save digest as Markdown: {str(e)}"
            logger.error(error_msg)
            raise DigestGeneratorError(error_msg) from e
    
    def _format_digest_as_markdown(self, digest: Digest) -> str:
        """
        Format a digest as Markdown text.
        
        Args:
            digest: Digest object to format
            
        Returns:
            str: Formatted Markdown content
        """
        lines = []
        
        # Header
        lines.append("# Email Digest")
        lines.append("")
        lines.append(f"**Generated:** {digest.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        # Summary statistics
        lines.append("## Summary")
        lines.append("")
        lines.append(f"- **Total Emails:** {digest.total_emails}")
        lines.append(f"- **Urgent Emails:** {digest.urgent_count}")
        lines.append(f"- **Categories:** {len(digest.categories)}")
        lines.append("")
        
        # Category distribution
        if digest.stats:
            lines.append("## Category Distribution")
            lines.append("")
            for stat in digest.stats:
                lines.append(f"- **{stat.category}:** {stat.count} emails ({stat.percentage}%)")
            lines.append("")
        
        # Emails by category
        lines.append("## Emails by Category")
        lines.append("")
        
        for category in digest.categories:
            emails = digest.emails_by_category[category]
            lines.append(f"### {category} ({len(emails)} emails)")
            lines.append("")
            
            for i, email in enumerate(emails, 1):
                lines.append(f"#### {i}. {email.subject}")
                lines.append("")
                lines.append(f"**From:** {email.sender_name} <{email.sender}>")
                lines.append(f"**Date:** {email.date.strftime('%Y-%m-%d %H:%M:%S')}")
                lines.append("")
                lines.append(f"**Summary:** {email.summary}")
                lines.append("")
                lines.append("---")
                lines.append("")
        
        return "\n".join(lines)
