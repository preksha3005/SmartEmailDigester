"""
Unit tests for NotificationService class.

Tests the Telegram notification functionality.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, AsyncMock
from telegram.error import TelegramError

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.backend.notification_service import NotificationService
from src.backend.models import Digest, ProcessedEmail, CategoryStats


@pytest.fixture
def sample_digest():
    """Create a sample digest for testing."""
    emails = [
        ProcessedEmail(
            id="1",
            sender="boss@company.com",
            sender_name="Boss Name",
            subject="Q4 Planning",
            body="Let's discuss Q4 planning...",
            date=datetime(2024, 12, 6, 10, 0, 0),
            category="Work",
            summary="Discussion about Q4 planning meeting."
        ),
        ProcessedEmail(
            id="2",
            sender="urgent@company.com",
            sender_name="Urgent Sender",
            subject="URGENT: Server Down",
            body="The production server is down!",
            date=datetime(2024, 12, 6, 12, 0, 0),
            category="Urgent",
            summary="Production server is experiencing downtime."
        ),
    ]
    
    return Digest(
        timestamp=datetime(2024, 12, 6, 14, 30, 0),
        total_emails=2,
        urgent_count=1,
        categories=["Work", "Urgent"],
        emails_by_category={
            "Work": [emails[0]],
            "Urgent": [emails[1]]
        },
        stats=[
            CategoryStats(category="Work", count=1, percentage=50.0),
            CategoryStats(category="Urgent", count=1, percentage=50.0)
        ]
    )


class TestNotificationServiceInit:
    """Test NotificationService initialization."""
    
    def test_init_valid_credentials(self):
        """Test initialization with valid credentials."""
        service = NotificationService(
            bot_token="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
            chat_id="123456789"
        )
        assert service.bot_token == "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"
        assert service.chat_id == "123456789"
        assert service.bot is not None
    
    def test_init_strips_whitespace(self):
        """Test that initialization strips whitespace from credentials."""
        service = NotificationService(
            bot_token="  test_token  ",
            chat_id="  test_chat_id  "
        )
        assert service.bot_token == "test_token"
        assert service.chat_id == "test_chat_id"
    
    def test_init_empty_bot_token(self):
        """Test that empty bot_token raises ValueError."""
        with pytest.raises(ValueError, match="bot_token cannot be empty"):
            NotificationService(bot_token="", chat_id="123456789")
    
    def test_init_empty_chat_id(self):
        """Test that empty chat_id raises ValueError."""
        with pytest.raises(ValueError, match="chat_id cannot be empty"):
            NotificationService(
                bot_token="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
                chat_id=""
            )
    
    def test_init_whitespace_only_bot_token(self):
        """Test that whitespace-only bot_token raises ValueError."""
        with pytest.raises(ValueError, match="bot_token cannot be empty"):
            NotificationService(bot_token="   ", chat_id="123456789")
    
    def test_init_whitespace_only_chat_id(self):
        """Test that whitespace-only chat_id raises ValueError."""
        with pytest.raises(ValueError, match="chat_id cannot be empty"):
            NotificationService(
                bot_token="123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11",
                chat_id="   "
            )


class TestSendDigestNotification:
    """Test send_digest_notification functionality."""
    
    @patch('src.backend.notification_service.Bot')
    def test_send_notification_success(self, mock_bot_class, sample_digest):
        """Test successful notification sending."""
        # Create mock bot instance
        mock_bot = Mock()
        mock_bot.send_message = AsyncMock()
        mock_bot_class.return_value = mock_bot
        
        service = NotificationService(
            bot_token="test_token",
            chat_id="test_chat_id"
        )
        
        result = service.send_digest_notification(sample_digest)
        
        assert result is True
    
    @patch('src.backend.notification_service.Bot')
    def test_send_notification_telegram_error(self, mock_bot_class, sample_digest):
        """Test that Telegram errors are handled gracefully."""
        # Create mock bot that raises TelegramError
        mock_bot = Mock()
        mock_bot.send_message = AsyncMock(side_effect=TelegramError("API Error"))
        mock_bot_class.return_value = mock_bot
        
        service = NotificationService(
            bot_token="test_token",
            chat_id="test_chat_id"
        )
        
        result = service.send_digest_notification(sample_digest)
        
        # Should return False but not crash
        assert result is False
    
    @patch('src.backend.notification_service.Bot')
    def test_send_notification_unexpected_error(self, mock_bot_class, sample_digest):
        """Test that unexpected errors are handled gracefully."""
        # Create mock bot that raises generic exception
        mock_bot = Mock()
        mock_bot.send_message = AsyncMock(side_effect=Exception("Unexpected error"))
        mock_bot_class.return_value = mock_bot
        
        service = NotificationService(
            bot_token="test_token",
            chat_id="test_chat_id"
        )
        
        result = service.send_digest_notification(sample_digest)
        
        # Should return False but not crash
        assert result is False


class TestMessageFormatting:
    """Test notification message formatting."""
    
    def test_format_message_basic(self, sample_digest):
        """Test basic message formatting."""
        service = NotificationService(
            bot_token="test_token",
            chat_id="test_chat_id"
        )
        
        message = service._format_notification_message(sample_digest)
        
        # Verify message contains key information
        assert "Inbox Whisperer Digest" in message
        assert "*Total Emails:* 2" in message
        assert "*Urgent:* 1" in message
        assert "*Categories:*" in message
        assert "Work: 1 (50.0%)" in message
        assert "Urgent: 1 (50.0%)" in message
        assert "2024-12-06 14:30:00" in message
    
    def test_format_message_no_urgent(self):
        """Test message formatting when there are no urgent emails."""
        digest = Digest(
            timestamp=datetime(2024, 12, 6, 14, 30, 0),
            total_emails=1,
            urgent_count=0,
            categories=["Personal"],
            emails_by_category={
                "Personal": [
                    ProcessedEmail(
                        id="1",
                        sender="friend@example.com",
                        sender_name="Friend",
                        subject="Hello",
                        body="Hi there!",
                        date=datetime(2024, 12, 6, 10, 0, 0),
                        category="Personal",
                        summary="Friendly greeting."
                    )
                ]
            },
            stats=[
                CategoryStats(category="Personal", count=1, percentage=100.0)
            ]
        )
        
        service = NotificationService(
            bot_token="test_token",
            chat_id="test_chat_id"
        )
        
        message = service._format_notification_message(digest)
        
        # Verify urgent count is not mentioned when it's 0
        assert "*Total Emails:* 1" in message
        # The urgent line should not appear
        lines = message.split('\n')
        urgent_lines = [line for line in lines if "*Urgent:*" in line]
        # Should not have a separate urgent count line when urgent_count is 0
        assert len(urgent_lines) == 0
    
    def test_format_message_empty_digest(self):
        """Test message formatting for empty digest."""
        digest = Digest(
            timestamp=datetime(2024, 12, 6, 14, 30, 0),
            total_emails=0,
            urgent_count=0,
            categories=[],
            emails_by_category={},
            stats=[]
        )
        
        service = NotificationService(
            bot_token="test_token",
            chat_id="test_chat_id"
        )
        
        message = service._format_notification_message(digest)
        
        # Verify message is still valid
        assert "Inbox Whisperer Digest" in message
        assert "*Total Emails:* 0" in message
        assert "2024-12-06 14:30:00" in message


class TestCategoryEmoji:
    """Test category emoji mapping."""
    
    def test_get_category_emoji_all_categories(self):
        """Test that all valid categories have emoji mappings."""
        service = NotificationService(
            bot_token="test_token",
            chat_id="test_chat_id"
        )
        
        categories = [
            "Work", "Personal", "Newsletters", "Promotions",
            "Urgent", "Low Priority", "Uncategorized"
        ]
        
        for category in categories:
            emoji = service._get_category_emoji(category)
            assert emoji is not None
            assert len(emoji) > 0
    
    def test_get_category_emoji_unknown_category(self):
        """Test that unknown categories get default emoji."""
        service = NotificationService(
            bot_token="test_token",
            chat_id="test_chat_id"
        )
        
        emoji = service._get_category_emoji("Unknown Category")
        assert emoji == "📁"  # Default folder emoji


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
