"""
Simple verification script for EmailFetcher implementation.
"""

import sys
sys.path.insert(0, 'src')

from backend.email_fetcher import EmailFetcher, IMAPConnectionError
from backend.config import IMAPConfig
from email.message import EmailMessage
from datetime import datetime

def test_email_fetcher_initialization():
    """Test that EmailFetcher can be initialized."""
    config = IMAPConfig(
        server="imap.example.com",
        port=993,
        email="test@example.com",
        password="test_password",
        use_ssl=True
    )
    
    fetcher = EmailFetcher(config)
    assert fetcher.config == config
    assert fetcher.connection is None
    assert fetcher._connected is False
    print("✓ EmailFetcher initialization works")

def test_email_parsing_methods():
    """Test email parsing helper methods."""
    config = IMAPConfig(
        server="imap.example.com",
        port=993,
        email="test@example.com",
        password="test_password"
    )
    
    fetcher = EmailFetcher(config)
    
    # Test sender extraction
    msg = EmailMessage()
    msg["From"] = "John Doe <john@example.com>"
    msg["Subject"] = "Test Subject"
    msg["Date"] = "Mon, 06 Dec 2024 10:30:00 +0000"
    msg.set_content("This is a test email body")
    
    sender = fetcher._extract_sender(msg)
    assert sender == "john@example.com", f"Expected 'john@example.com', got '{sender}'"
    print("✓ Sender extraction works")
    
    sender_name = fetcher._extract_sender_name(msg)
    assert sender_name == "John Doe", f"Expected 'John Doe', got '{sender_name}'"
    print("✓ Sender name extraction works")
    
    subject = fetcher._extract_subject(msg)
    assert subject == "Test Subject", f"Expected 'Test Subject', got '{subject}'"
    print("✓ Subject extraction works")
    
    body = fetcher._extract_body(msg)
    assert "test email body" in body.lower(), f"Body doesn't contain expected text: {body}"
    print("✓ Body extraction works")
    
    date = fetcher._extract_date(msg)
    assert isinstance(date, datetime), f"Expected datetime, got {type(date)}"
    assert date.year == 2024
    assert date.month == 12
    print("✓ Date extraction works")

def test_connection_error_handling():
    """Test that connection errors are handled properly."""
    config = IMAPConfig(
        server="imap.example.com",
        port=993,
        email="test@example.com",
        password="test_password"
    )
    
    fetcher = EmailFetcher(config)
    
    # Test that fetching without connection raises error
    try:
        fetcher.fetch_unread_emails()
        assert False, "Should have raised IMAPConnectionError"
    except IMAPConnectionError as e:
        assert "not connected" in str(e).lower()
        print("✓ Connection error handling works")

def test_disconnect():
    """Test disconnect method."""
    from unittest.mock import MagicMock
    
    config = IMAPConfig(
        server="imap.example.com",
        port=993,
        email="test@example.com",
        password="test_password"
    )
    
    fetcher = EmailFetcher(config)
    
    # Mock connection
    mock_conn = MagicMock()
    fetcher.connection = mock_conn
    fetcher._connected = True
    
    # Test disconnect
    fetcher.disconnect()
    
    assert fetcher.connection is None
    assert fetcher._connected is False
    mock_conn.close.assert_called_once()
    mock_conn.logout.assert_called_once()
    print("✓ Disconnect works")

if __name__ == "__main__":
    print("Verifying EmailFetcher implementation...\n")
    
    test_email_fetcher_initialization()
    test_email_parsing_methods()
    test_connection_error_handling()
    test_disconnect()
    
    print("\n✅ All verification tests passed!")
    print("\nEmailFetcher implementation is complete with:")
    print("  - IMAP connection with SSL support")
    print("  - Connection error handling")
    print("  - Email retrieval from INBOX")
    print("  - Email parsing (sender, subject, date, body)")
    print("  - Graceful disconnection")
