"""
Notification service for Inbox Whisperer backend.

This module provides Telegram notification functionality for digest summaries.
"""

import logging
from typing import Optional
from telegram import Bot
from telegram.error import TelegramError
from src.backend.models import Digest
from src.backend.security import HTTPSValidator, get_auditor


logger = logging.getLogger(__name__)


class NotificationService:
    """
    Service for sending Telegram notifications about email digests.
    
    Handles API failures gracefully by logging errors without crashing.
    """
    
    def __init__(self, bot_token: str, chat_id: str):
        """
        Initialize the notification service.
        
        Args:
            bot_token: Telegram bot token for authentication
            chat_id: Telegram chat ID to send notifications to
            
        Raises:
            ValueError: If bot_token or chat_id is empty
        """
        if not bot_token or not bot_token.strip():
            raise ValueError("Telegram bot_token cannot be empty")
        if not chat_id or not chat_id.strip():
            raise ValueError("Telegram chat_id cannot be empty")
        
        self.bot_token = bot_token.strip()
        self.chat_id = chat_id.strip()
        
        # Validate HTTPS for Telegram API
        telegram_api_url = "https://api.telegram.org"
        HTTPSValidator.validate_https_url(telegram_api_url, "Telegram API")
        
        self.bot = Bot(token=self.bot_token)
        self.auditor = get_auditor()
    
    def send_digest_notification(self, digest: Digest) -> bool:
        """
        Send a notification message with digest summary.
        
        Formats a message containing:
        - Total email count
        - Urgent email count
        - Category breakdown
        
        Args:
            digest: The email digest to summarize in the notification
            
        Returns:
            bool: True if notification was sent successfully, False otherwise
        """
        try:
            message = self._format_notification_message(digest)
            
            # Validate destination and log transmission
            self.auditor.validate_destination(
                "https://api.telegram.org", 
                'telegram'
            )
            self.auditor.log_transmission(
                'telegram', 
                'api.telegram.org', 
                'digest_notification'
            )
            
            # Send the message synchronously
            # Note: python-telegram-bot v20+ uses async by default,
            # but we can use the sync context manager for simpler code
            import asyncio
            
            # Run the async send in a sync context
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(
                    self.bot.send_message(
                        chat_id=self.chat_id,
                        text=message,
                        parse_mode='Markdown'
                    )
                )
                logger.info(f"Telegram notification sent successfully to chat {self.chat_id}")
                return True
            finally:
                loop.close()
                
        except TelegramError as e:
            logger.error(f"Failed to send Telegram notification: {e}")
            self.auditor.log_transmission(
                'telegram', 
                'api.telegram.org', 
                'digest_notification',
                success=False
            )
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending Telegram notification: {e}")
            self.auditor.log_transmission(
                'telegram', 
                'api.telegram.org', 
                'digest_notification',
                success=False
            )
            return False
    
    def _format_notification_message(self, digest: Digest) -> str:
        """
        Format the digest summary into a notification message.
        
        Args:
            digest: The email digest to format
            
        Returns:
            str: Formatted notification message
        """
        # Build the message header
        lines = [
            "📬 *Inbox Whisperer Digest*",
            "",
            f"📊 *Total Emails:* {digest.total_emails}",
        ]
        
        # Add urgent count if there are urgent emails
        if digest.urgent_count > 0:
            lines.append(f"⚠️ *Urgent:* {digest.urgent_count}")
        
        # Add category breakdown
        if digest.stats:
            lines.append("")
            lines.append("📋 *Categories:*")
            for stat in digest.stats:
                # Use emoji based on category
                emoji = self._get_category_emoji(stat.category)
                lines.append(f"{emoji} {stat.category}: {stat.count} ({stat.percentage:.1f}%)")
        
        # Add timestamp
        lines.append("")
        lines.append(f"🕐 Generated: {digest.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        
        return "\n".join(lines)
    
    def _get_category_emoji(self, category: str) -> str:
        """
        Get the appropriate emoji for a category.
        
        Args:
            category: The category name
            
        Returns:
            str: Emoji representing the category
        """
        emoji_map = {
            "Work": "💼",
            "Personal": "👤",
            "Newsletters": "📰",
            "Promotions": "🏷️",
            "Urgent": "⚠️",
            "Low Priority": "📉",
            "Uncategorized": "📁"
        }
        return emoji_map.get(category, "📁")
