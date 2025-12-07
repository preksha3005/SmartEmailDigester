"""
Email fetching module for Inbox Whisperer backend.

This module provides functionality to connect to IMAP servers and retrieve
unread emails with full content parsing.
"""

import imaplib
import email
from email.header import decode_header
from email.utils import parsedate_to_datetime
from typing import List, Optional
from datetime import datetime
import logging

from .models import RawEmail
from .config import IMAPConfig


logger = logging.getLogger(__name__)


class EmailFetcherError(Exception):
    """Base exception for email fetcher errors."""
    pass


class IMAPConnectionError(EmailFetcherError):
    """Exception raised when IMAP connection fails."""
    pass


class EmailParsingError(EmailFetcherError):
    """Exception raised when email parsing fails."""
    pass


class EmailFetcher:
    """
    Email fetcher that connects to IMAP server and retrieves unread emails.
    
    This class handles IMAP connection management, email retrieval, and parsing
    of email content into RawEmail objects.
    """
    
    def __init__(self, config: IMAPConfig):
        """
        Initialize EmailFetcher with IMAP configuration.
        
        Args:
            config: IMAPConfig object containing server details and credentials
        """
        self.config = config
        self.connection: Optional[imaplib.IMAP4_SSL] = None
        self._connected = False
    
    def connect(self) -> bool:
        """
        Establish IMAP connection to the mail server.
        
        Returns:
            bool: True if connection successful
            
        Raises:
            IMAPConnectionError: If connection fails due to network, authentication,
                               or server issues
        """
        try:
            # Establish SSL connection
            if self.config.use_ssl:
                logger.info(
                    f"Connecting to IMAP server: {self.config.server}:{self.config.port} (SSL)"
                )
                self.connection = imaplib.IMAP4_SSL(
                    self.config.server,
                    self.config.port
                )
            else:
                logger.info(
                    f"Connecting to IMAP server: {self.config.server}:{self.config.port}"
                )
                self.connection = imaplib.IMAP4(
                    self.config.server,
                    self.config.port
                )
            
            # Authenticate
            logger.debug(f"Authenticating as {self.config.email}")
            self.connection.login(self.config.email, self.config.password)
            
            self._connected = True
            logger.info("Connected successfully")
            return True
            
        except imaplib.IMAP4.error as e:
            error_msg = f"IMAP authentication failed: {str(e)}"
            logger.error(error_msg)
            raise IMAPConnectionError(error_msg) from e
            
        except ConnectionRefusedError as e:
            error_msg = (
                f"Connection refused by server {self.config.server}:{self.config.port}. "
                f"Please check server address and port."
            )
            logger.error(error_msg)
            raise IMAPConnectionError(error_msg) from e
            
        except TimeoutError as e:
            error_msg = (
                f"Connection timeout to {self.config.server}:{self.config.port}. "
                f"Please check network connectivity."
            )
            logger.error(error_msg)
            raise IMAPConnectionError(error_msg) from e
            
        except Exception as e:
            error_msg = (
                f"Unexpected error connecting to IMAP server: {str(e)}"
            )
            logger.error(error_msg)
            raise IMAPConnectionError(error_msg) from e
    
    def disconnect(self) -> None:
        """
        Close IMAP connection gracefully.
        
        This method safely closes the connection and handles any errors
        that may occur during disconnection.
        """
        if self.connection and self._connected:
            try:
                logger.debug("Closing IMAP connection")
                self.connection.close()
                self.connection.logout()
                logger.info("Disconnected successfully")
            except Exception as e:
                logger.warning(f"Error during disconnect: {str(e)}")
            finally:
                self.connection = None
                self._connected = False

    def fetch_unread_emails(self, limit: Optional[int] = None) -> List[RawEmail]:
        """
        Fetch all unread emails from the inbox folder.
        
        Args:
            limit: Optional maximum number of emails to fetch (most recent first)
        
        Returns:
            List[RawEmail]: List of parsed email objects
            
        Raises:
            IMAPConnectionError: If not connected or connection lost
            EmailParsingError: If email parsing fails
        """
        if not self._connected or not self.connection:
            raise IMAPConnectionError(
                "Not connected to IMAP server. Call connect() first."
            )
        
        try:
            # Select inbox folder
            logger.debug("Selecting INBOX folder")
            status, messages = self.connection.select("INBOX")
            
            if status != "OK":
                raise IMAPConnectionError(
                    f"Failed to select INBOX folder: {messages}"
                )
            
            # Search for unread emails
            logger.debug("Searching for UNSEEN emails")
            status, message_ids = self.connection.search(None, "UNSEEN")
            
            if status != "OK":
                raise IMAPConnectionError(
                    f"Failed to search for unread emails: {message_ids}"
                )
            
            # Parse message IDs
            if not message_ids[0]:
                logger.info("No unread emails found")
                return []
            
            email_ids = message_ids[0].split()
            logger.info(f"Found {len(email_ids)} unread emails")
            
            # Apply limit if specified (get most recent emails)
            if limit and limit > 0:
                email_ids = email_ids[-limit:]  # Get last N emails (most recent)
                logger.info(f"Limiting to {len(email_ids)} most recent emails")
            
            # Fetch and parse each email
            emails = []
            for i, email_id in enumerate(email_ids, 1):
                try:
                    logger.debug(f"Fetching email {i}/{len(email_ids)}")
                    raw_email = self._fetch_and_parse_email(email_id)
                    emails.append(raw_email)
                except EmailParsingError as e:
                    logger.warning(
                        f"Failed to parse email {email_id.decode()}: {str(e)}. Skipping."
                    )
                    continue
            
            logger.info(f"Successfully fetched {len(emails)} emails")
            return emails
            
        except imaplib.IMAP4.error as e:
            error_msg = f"IMAP error while fetching emails: {str(e)}"
            logger.error(error_msg)
            raise IMAPConnectionError(error_msg) from e
            
        except Exception as e:
            if isinstance(e, (IMAPConnectionError, EmailParsingError)):
                raise
            error_msg = f"Unexpected error fetching emails: {str(e)}"
            logger.error(error_msg)
            raise EmailFetcherError(error_msg) from e
    
    def _fetch_and_parse_email(self, email_id: bytes) -> RawEmail:
        """
        Fetch and parse a single email by ID.
        
        Args:
            email_id: Email ID as bytes
            
        Returns:
            RawEmail: Parsed email object
            
        Raises:
            EmailParsingError: If email cannot be fetched or parsed
        """
        try:
            # Fetch email data
            status, msg_data = self.connection.fetch(email_id, "(RFC822)")
            
            if status != "OK":
                raise EmailParsingError(
                    f"Failed to fetch email {email_id.decode()}"
                )
            
            # Parse email message
            raw_email = msg_data[0][1]
            email_message = email.message_from_bytes(raw_email)
            
            # Extract fields
            email_id_str = email_id.decode()
            sender = self._extract_sender(email_message)
            sender_name = self._extract_sender_name(email_message)
            subject = self._extract_subject(email_message)
            body = self._extract_body(email_message)
            date = self._extract_date(email_message)
            
            # Create RawEmail object
            return RawEmail(
                id=email_id_str,
                sender=sender,
                sender_name=sender_name,
                subject=subject,
                body=body,
                date=date
            )
            
        except Exception as e:
            if isinstance(e, EmailParsingError):
                raise
            raise EmailParsingError(
                f"Failed to parse email {email_id.decode()}: {str(e)}"
            ) from e
    
    def _extract_sender(self, email_message: email.message.Message) -> str:
        """
        Extract sender email address from email message.
        
        Args:
            email_message: Parsed email message
            
        Returns:
            str: Sender email address
        """
        from_header = email_message.get("From", "")
        
        # Parse email address from "Name <email@example.com>" format
        if "<" in from_header and ">" in from_header:
            start = from_header.index("<") + 1
            end = from_header.index(">")
            sender = from_header[start:end].strip()
        else:
            sender = from_header.strip()
        
        # Fallback if empty
        if not sender:
            sender = "unknown@unknown.com"
        
        return sender
    
    def _extract_sender_name(self, email_message: email.message.Message) -> str:
        """
        Extract sender display name from email message.
        
        Args:
            email_message: Parsed email message
            
        Returns:
            str: Sender display name
        """
        from_header = email_message.get("From", "")
        
        # Parse name from "Name <email@example.com>" format
        if "<" in from_header:
            name = from_header[:from_header.index("<")].strip()
            # Decode if encoded
            if name:
                decoded_parts = decode_header(name)
                name_parts = []
                for part, encoding in decoded_parts:
                    if isinstance(part, bytes):
                        name_parts.append(
                            part.decode(encoding or "utf-8", errors="replace")
                        )
                    else:
                        name_parts.append(part)
                name = " ".join(name_parts).strip()
        else:
            name = from_header.strip()
        
        # Fallback to email address if no name
        if not name:
            name = self._extract_sender(email_message)
        
        return name
    
    def _extract_subject(self, email_message: email.message.Message) -> str:
        """
        Extract and decode subject from email message.
        
        Args:
            email_message: Parsed email message
            
        Returns:
            str: Decoded subject line
        """
        subject = email_message.get("Subject", "")
        
        if not subject:
            return "(No Subject)"
        
        # Decode subject if encoded
        decoded_parts = decode_header(subject)
        subject_parts = []
        
        for part, encoding in decoded_parts:
            if isinstance(part, bytes):
                subject_parts.append(
                    part.decode(encoding or "utf-8", errors="replace")
                )
            else:
                subject_parts.append(part)
        
        return " ".join(subject_parts).strip() or "(No Subject)"
    
    def _extract_body(self, email_message: email.message.Message) -> str:
        """
        Extract body content from email message.
        
        Handles both plain text and HTML emails, preferring plain text.
        
        Args:
            email_message: Parsed email message
            
        Returns:
            str: Email body content
        """
        body = ""
        
        # Handle multipart messages
        if email_message.is_multipart():
            for part in email_message.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))
                
                # Skip attachments
                if "attachment" in content_disposition:
                    continue
                
                # Get plain text parts
                if content_type == "text/plain":
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            charset = part.get_content_charset() or "utf-8"
                            body = payload.decode(charset, errors="replace")
                            break  # Prefer first plain text part
                    except Exception as e:
                        logger.debug(f"Failed to decode email part: {str(e)}")
                        continue
                
                # Fallback to HTML if no plain text
                if not body and content_type == "text/html":
                    try:
                        payload = part.get_payload(decode=True)
                        if payload:
                            charset = part.get_content_charset() or "utf-8"
                            body = payload.decode(charset, errors="replace")
                    except Exception as e:
                        logger.debug(f"Failed to decode HTML part: {str(e)}")
                        continue
        else:
            # Handle non-multipart messages
            try:
                payload = email_message.get_payload(decode=True)
                if payload:
                    charset = email_message.get_content_charset() or "utf-8"
                    body = payload.decode(charset, errors="replace")
            except Exception as e:
                logger.debug(f"Failed to decode email body: {str(e)}")
                body = str(email_message.get_payload())
        
        # Fallback if body is still empty
        if not body or not body.strip():
            body = "(Empty body)"
        
        return body.strip()
    
    def _extract_date(self, email_message: email.message.Message) -> datetime:
        """
        Extract and parse date from email message.
        
        Args:
            email_message: Parsed email message
            
        Returns:
            datetime: Email timestamp
        """
        date_header = email_message.get("Date", "")
        
        if date_header:
            try:
                return parsedate_to_datetime(date_header)
            except Exception as e:
                logger.debug(f"Failed to parse date '{date_header}': {str(e)}")
        
        # Fallback to current time if date parsing fails
        logger.warning("Using current time as fallback for email date")
        return datetime.now()
