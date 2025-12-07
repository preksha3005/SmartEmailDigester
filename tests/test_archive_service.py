"""
Unit tests for ArchiveService class.

Tests the core functionality of email archiving.
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
import imaplib

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.backend.archive_service import (
    ArchiveService,
    ArchiveServiceError
)


@pytest.fixture
def mock_imap_connection():
    """Create a mock IMAP connection."""
    mock_conn = MagicMock(spec=imaplib.IMAP4_SSL)
    mock_conn.select.return_value = ("OK", [b"1"])
    mock_conn.list.return_value = ("OK", [b'(\\HasNoChildren) "/" "Archive"'])
    return mock_conn


@pytest.fixture
def archive_service(mock_imap_connection):
    """Create an ArchiveService instance with mock connection."""
    return ArchiveService(mock_imap_connection)


class TestArchiveServiceInit:
    """Test ArchiveService initialization."""
    
    def test_init_with_valid_connection(self, mock_imap_connection):
        """Test initialization with valid IMAP connection."""
        service = ArchiveService(mock_imap_connection)
        assert service.connection == mock_imap_connection
        assert service._archive_folder == "Archive"
    
    def test_init_with_none_connection(self):
        """Test initialization with None connection raises error."""
        with pytest.raises(ValueError) as exc_info:
            ArchiveService(None)
        assert "cannot be None" in str(exc_info.value)


class TestArchiveEmails:
    """Test archive_emails method."""
    
    def test_archive_emails_empty_list(self, archive_service):
        """Test archiving with empty email list."""
        result = archive_service.archive_emails([])
        assert result == 0
    
    def test_archive_emails_success(self, archive_service, mock_imap_connection):
        """Test successful archiving of emails."""
        # Setup mock responses
        mock_imap_connection.store.return_value = ("OK", [b""])
        mock_imap_connection.copy.return_value = ("OK", [b""])
        mock_imap_connection.expunge.return_value = ("OK", [b""])
        
        # Archive emails
        email_ids = ["1", "2", "3"]
        result = archive_service.archive_emails(email_ids)
        
        # Verify
        assert result == 3
        assert mock_imap_connection.select.called
        assert mock_imap_connection.store.call_count >= 3  # At least 3 calls (mark read + delete)
        assert mock_imap_connection.copy.call_count == 3
    
    def test_archive_emails_partial_failure(self, archive_service, mock_imap_connection):
        """Test archiving with some failures continues processing."""
        # Setup mock to fail on second email
        call_count = [0]
        
        def store_side_effect(*args, **kwargs):
            call_count[0] += 1
            if call_count[0] == 3:  # Fail on second email's mark as read
                raise imaplib.IMAP4.error("Store failed")
            return ("OK", [b""])
        
        mock_imap_connection.store.side_effect = store_side_effect
        mock_imap_connection.copy.return_value = ("OK", [b""])
        mock_imap_connection.expunge.return_value = ("OK", [b""])
        
        # Archive emails
        email_ids = ["1", "2", "3"]
        result = archive_service.archive_emails(email_ids)
        
        # Verify - should succeed for 2 out of 3
        assert result == 2
    
    def test_archive_emails_inbox_select_failure(self, archive_service, mock_imap_connection):
        """Test archiving fails if INBOX selection fails."""
        mock_imap_connection.select.return_value = ("NO", [b""])
        
        with pytest.raises(ArchiveServiceError) as exc_info:
            archive_service.archive_emails(["1"])
        
        assert "INBOX" in str(exc_info.value)


class TestEnsureArchiveFolder:
    """Test _ensure_archive_folder_exists method."""
    
    def test_archive_folder_exists(self, archive_service, mock_imap_connection):
        """Test when archive folder already exists."""
        mock_imap_connection.list.return_value = (
            "OK", 
            [b'(\\HasNoChildren) "/" "Archive"']
        )
        
        # Should not raise error
        archive_service._ensure_archive_folder_exists()
        
        # Should not call create
        mock_imap_connection.create.assert_not_called()
    
    def test_archive_folder_not_exists(self, archive_service, mock_imap_connection):
        """Test when archive folder doesn't exist."""
        mock_imap_connection.list.return_value = (
            "OK", 
            [b'(\\HasNoChildren) "/" "INBOX"']
        )
        mock_imap_connection.create.return_value = ("OK", [b""])
        
        # Should create folder
        archive_service._ensure_archive_folder_exists()
        
        # Verify create was called
        mock_imap_connection.create.assert_called_once_with("Archive")


class TestArchiveSingleEmail:
    """Test _archive_single_email method."""
    
    def test_archive_single_email_success(self, archive_service, mock_imap_connection):
        """Test successful archiving of a single email."""
        mock_imap_connection.store.return_value = ("OK", [b""])
        mock_imap_connection.copy.return_value = ("OK", [b""])
        mock_imap_connection.expunge.return_value = ("OK", [b""])
        
        # Should not raise error
        archive_service._archive_single_email("123")
        
        # Verify operations
        assert mock_imap_connection.store.call_count == 2  # Mark read + mark deleted
        mock_imap_connection.copy.assert_called_once()
        mock_imap_connection.expunge.assert_called_once()
    
    def test_archive_single_email_mark_read_failure(self, archive_service, mock_imap_connection):
        """Test archiving fails if marking as read fails."""
        mock_imap_connection.store.return_value = ("NO", [b""])
        
        with pytest.raises(Exception) as exc_info:
            archive_service._archive_single_email("123")
        
        assert "mark" in str(exc_info.value).lower() and "read" in str(exc_info.value).lower()
    
    def test_archive_single_email_copy_failure(self, archive_service, mock_imap_connection):
        """Test archiving fails if copy fails."""
        # First store (mark read) succeeds, copy fails
        mock_imap_connection.store.return_value = ("OK", [b""])
        mock_imap_connection.copy.return_value = ("NO", [b""])
        
        with pytest.raises(Exception) as exc_info:
            archive_service._archive_single_email("123")
        
        assert "copy" in str(exc_info.value).lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
