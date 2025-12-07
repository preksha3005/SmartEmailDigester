"""
Unit tests for EmailFetcher class.

Tests the core functionality of email fetching and parsing.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime
from email.message import EmailMessage

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.backend.email_fetcher import (
    EmailFetcher,
    IMAPConnectionError,
    EmailParsingError
)
from src.backend.config import IMAPConfig
from src.backend.models import RawEmail


@pytest.fixture
def imap_config():
    """Create a test IMAP configuration."""
    return IMAPConfig(
        server="imap.example.com",
        port=993,
        email="test@example.com",
        password="test_password",
        use_ssl=True
    )


@pytest.fixture
def email_fetcher(imap_config):
    """Create an EmailFetcher instance."""
    return EmailFetcher(imap_config)


class TestEmailFetcherConnection:
    """Test EmailFetcher connection methods."""
    
    def test_init(self, email_fetcher, imap_config):
        """Test EmailFetcher initialization."""
        assert email_fetcher.config == imap_config
        assert email_fetcher.connection is None
        assert email_fetcher._connected is False
    
    @patch('imaplib.IMAP4_SSL')
    def test_connect_success(self, mock_imap_ssl, email_fetcher):
        """Test successful IMAP connection."""
        # Setup mock
        mock_connection = MagicMock()
        mock_imap_ssl.return_value = mock_connection
        
        # Test connection
        result = email_fetcher.connect()
        
        # Verify
        assert result is True
        assert email_fetcher._connected is True
        mock_imap_ssl.assert_called_once_with("imap.example.com", 993)
        mock_connection.login.assert_called_once_with("test@example.com", "test_password")
    
    @patch('imaplib.IMAP4_SSL')
    def test_connect_authentication_failure(self, mock_imap_ssl, email_fetcher):
        """Test connection failure due to authentication error."""
        # Setup mock to raise authentication error
        mock_connection = MagicMock()
        mock_connection.login.side_effect = Exception("Authentication failed")
        mock_imap_ssl.return_value = mock_connection
        
        # Test connection
        with pytest.raises(IMAPConnectionError) as exc_info:
            email_fetcher.connect()
        
        assert "authentication failed" in str(exc_info.value).lower()
    
    def test_disconnect(self, email_fetcher):
        """Test IMAP disconnection."""
        # Setup mock connection
        mock_connection = MagicMock()
        email_fetcher.connection = mock_connection
        email_fetcher._connected = True
        
        # Test disconnection
        email_fetcher.disconnect()
        
        # Verify
        assert email_fetcher.connection is None
        assert email_fetcher._connected is False
        mock_connection.close.assert_called_once()
        mock_connection.logout.assert_called_once()


class TestEmailFetcherRetrieval:
    """Test EmailFetcher email retrieval methods."""
    
    def test_fetch_unread_emails_not_connected(self, email_fetcher):
        """Test fetching emails when not connected raises error."""
        with pytest.raises(IMAPConnectionError) as exc_info:
            email_fetcher.fetch_unread_emails()
        
        assert "not connected" in str(exc_info.value).lower()
    
    @patch('imaplib.IMAP4_SSL')
    def test_fetch_unread_emails_no_emails(self, mock_imap_ssl, email_fetcher):
        """Test fetching when no unread emails exist."""
        # Setup mock connection
        mock_connection = MagicMock()
        mock_connection.select.return_value = ("OK", [b"0"])
        mock_connection.search.return_value = ("OK", [b""])
        mock_imap_ssl.return_value = mock_connection
        
        # Connect and fetch
        email_fetcher.connect()
        emails = email_fetcher.fetch_unread_emails()
        
        # Verify
        assert emails == []
        mock_connection.select.assert_called_once_with("INBOX")
        mock_connection.search.assert_called_once_with(None, "UNSEEN")


class TestEmailParsing:
    """Test email parsing methods."""
    
    def test_extract_sender_simple(self, email_fetcher):
        """Test extracting sender from simple email address."""
        msg = EmailMessage()
        msg["From"] = "test@example.com"
        
        sender = email_fetcher._extract_sender(msg)
        assert sender == "test@example.com"
    
    def test_extract_sender_with_name(self, email_fetcher):
        """Test extracting sender from email with display name."""
        msg = EmailMessage()
        msg["From"] = "John Doe <john@example.com>"
        
        sender = email_fetcher._extract_sender(msg)
        assert sender == "john@example.com"
    
    def test_extract_sender_name(self, email_fetcher):
        """Test extracting sender display name."""
        msg = EmailMessage()
        msg["From"] = "John Doe <john@example.com>"
        
        name = email_fetcher._extract_sender_name(msg)
        assert name == "John Doe"
    
    def test_extract_subject(self, email_fetcher):
        """Test extracting email subject."""
        msg = EmailMessage()
        msg["Subject"] = "Test Subject"
        
        subject = email_fetcher._extract_subject(msg)
        assert subject == "Test Subject"
    
    def test_extract_subject_empty(self, email_fetcher):
        """Test extracting empty subject."""
        msg = EmailMessage()
        
        subject = email_fetcher._extract_subject(msg)
        assert subject == "(No Subject)"
    
    def test_extract_body_plain_text(self, email_fetcher):
        """Test extracting plain text body."""
        msg = EmailMessage()
        msg.set_content("This is the email body")
        
        body = email_fetcher._extract_body(msg)
        assert "This is the email body" in body
    
    def test_extract_date(self, email_fetcher):
        """Test extracting email date."""
        msg = EmailMessage()
        msg["Date"] = "Mon, 06 Dec 2024 10:30:00 +0000"
        
        date = email_fetcher._extract_date(msg)
        assert isinstance(date, datetime)
        assert date.year == 2024
        assert date.month == 12
        assert date.day == 6


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
