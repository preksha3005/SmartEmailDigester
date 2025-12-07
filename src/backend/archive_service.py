"""
Archive service module for Inbox Whisperer backend.

This module provides functionality to archive low-priority emails by moving them
to an archive folder and marking them as read.
"""

import imaplib
import logging
from typing import List, Optional


logger = logging.getLogger(__name__)


class ArchiveServiceError(Exception):
    """Base exception for archive service errors."""
    pass


class ArchiveService:
    """
    Archive service that moves emails to archive folder and marks them as read.
    
    This class handles archiving operations for low-priority emails, moving them
    from the inbox to an archive folder while marking them as read.
    """
    
    def __init__(self, imap_connection: imaplib.IMAP4_SSL):
        """
        Initialize ArchiveService with an active IMAP connection.
        
        Args:
            imap_connection: Active IMAP connection (IMAP4_SSL or IMAP4)
            
        Raises:
            ValueError: If imap_connection is None
        """
        if imap_connection is None:
            raise ValueError("IMAP connection cannot be None")
        
        self.connection = imap_connection
        self._archive_folder = "Archive"
    
    def archive_emails(self, email_ids: List[str]) -> int:
        """
        Archive specified emails by moving them to archive folder and marking as read.
        
        This method processes each email individually and continues even if some
        operations fail. Failed operations are logged but don't stop processing.
        
        Args:
            email_ids: List of email IDs to archive
            
        Returns:
            int: Count of successfully archived emails
            
        Raises:
            ArchiveServiceError: If a critical error occurs during archiving
        """
        if not email_ids:
            logger.info("No emails to archive")
            return 0
        
        logger.info(f"Archiving {len(email_ids)} emails")
        
        # Ensure we're in the INBOX folder
        try:
            status, _ = self.connection.select("INBOX")
            if status != "OK":
                raise ArchiveServiceError("Failed to select INBOX folder")
        except imaplib.IMAP4.error as e:
            raise ArchiveServiceError(f"IMAP error selecting INBOX: {str(e)}") from e
        
        # Ensure archive folder exists
        self._ensure_archive_folder_exists()
        
        # Archive each email individually
        success_count = 0
        for email_id in email_ids:
            try:
                self._archive_single_email(email_id)
                success_count += 1
                logger.debug(f"Successfully archived email {email_id}")
            except Exception as e:
                logger.warning(
                    f"Failed to archive email {email_id}: {str(e)}. Continuing with next email."
                )
                continue
        
        logger.info(
            f"Archived {success_count}/{len(email_ids)} emails successfully"
        )
        return success_count
    
    def _ensure_archive_folder_exists(self) -> None:
        """
        Ensure the archive folder exists, create it if it doesn't.
        
        Raises:
            ArchiveServiceError: If folder creation fails
        """
        try:
            # List folders to check if archive exists
            status, folders = self.connection.list()
            if status != "OK":
                raise ArchiveServiceError("Failed to list folders")
            
            # Check if Archive folder exists
            archive_exists = False
            for folder in folders:
                folder_str = folder.decode() if isinstance(folder, bytes) else str(folder)
                if self._archive_folder in folder_str or '"Archive"' in folder_str:
                    archive_exists = True
                    break
            
            # Create archive folder if it doesn't exist
            if not archive_exists:
                logger.info(f"Creating {self._archive_folder} folder")
                status, _ = self.connection.create(self._archive_folder)
                if status != "OK":
                    raise ArchiveServiceError(
                        f"Failed to create {self._archive_folder} folder"
                    )
                logger.info(f"{self._archive_folder} folder created successfully")
            
        except imaplib.IMAP4.error as e:
            raise ArchiveServiceError(
                f"IMAP error ensuring archive folder exists: {str(e)}"
            ) from e
    
    def _archive_single_email(self, email_id: str) -> None:
        """
        Archive a single email by copying to archive folder and marking as read.
        
        Args:
            email_id: Email ID to archive
            
        Raises:
            Exception: If archiving fails for this email
        """
        # Convert email_id to bytes if it's a string
        email_id_bytes = email_id.encode() if isinstance(email_id, str) else email_id
        
        # Mark email as read (add \Seen flag)
        try:
            status, _ = self.connection.store(
                email_id_bytes,
                '+FLAGS',
                '\\Seen'
            )
            if status != "OK":
                raise Exception(f"Failed to mark email {email_id} as read")
        except imaplib.IMAP4.error as e:
            raise Exception(f"IMAP error marking email as read: {str(e)}") from e
        
        # Copy email to archive folder
        try:
            status, _ = self.connection.copy(
                email_id_bytes,
                self._archive_folder
            )
            if status != "OK":
                raise Exception(
                    f"Failed to copy email {email_id} to {self._archive_folder}"
                )
        except imaplib.IMAP4.error as e:
            raise Exception(f"IMAP error copying email: {str(e)}") from e
        
        # Delete email from inbox (mark for deletion)
        try:
            status, _ = self.connection.store(
                email_id_bytes,
                '+FLAGS',
                '\\Deleted'
            )
            if status != "OK":
                raise Exception(f"Failed to mark email {email_id} for deletion")
        except imaplib.IMAP4.error as e:
            raise Exception(f"IMAP error marking email for deletion: {str(e)}") from e
        
        # Expunge to permanently remove deleted emails
        try:
            self.connection.expunge()
        except imaplib.IMAP4.error as e:
            # Log but don't fail - email is already copied and marked
            logger.warning(f"Failed to expunge deleted emails: {str(e)}")
