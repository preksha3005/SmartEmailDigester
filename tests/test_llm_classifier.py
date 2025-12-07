"""
Unit tests for LLM classifier module.
"""

import pytest
from datetime import datetime
from src.backend.models import RawEmail, ProcessedEmail
from src.backend.llm_classifier import group_emails_by_category


class TestGroupEmailsByCategory:
    """Test the group_emails_by_category function."""
    
    def test_group_emails_single_category(self):
        """Test grouping emails when all belong to the same category."""
        emails = [
            ProcessedEmail(
                id="1",
                sender="test1@example.com",
                sender_name="Test User 1",
                subject="Subject 1",
                body="Body 1",
                date=datetime.now(),
                category="Work",
                summary="Summary 1"
            ),
            ProcessedEmail(
                id="2",
                sender="test2@example.com",
                sender_name="Test User 2",
                subject="Subject 2",
                body="Body 2",
                date=datetime.now(),
                category="Work",
                summary="Summary 2"
            )
        ]
        
        grouped = group_emails_by_category(emails)
        
        assert len(grouped) == 1
        assert "Work" in grouped
        assert len(grouped["Work"]) == 2
        assert grouped["Work"][0].id == "1"
        assert grouped["Work"][1].id == "2"
    
    def test_group_emails_multiple_categories(self):
        """Test grouping emails across multiple categories."""
        emails = [
            ProcessedEmail(
                id="1",
                sender="test1@example.com",
                sender_name="Test User 1",
                subject="Subject 1",
                body="Body 1",
                date=datetime.now(),
                category="Work",
                summary="Summary 1"
            ),
            ProcessedEmail(
                id="2",
                sender="test2@example.com",
                sender_name="Test User 2",
                subject="Subject 2",
                body="Body 2",
                date=datetime.now(),
                category="Personal",
                summary="Summary 2"
            ),
            ProcessedEmail(
                id="3",
                sender="test3@example.com",
                sender_name="Test User 3",
                subject="Subject 3",
                body="Body 3",
                date=datetime.now(),
                category="Work",
                summary="Summary 3"
            )
        ]
        
        grouped = group_emails_by_category(emails)
        
        assert len(grouped) == 2
        assert "Work" in grouped
        assert "Personal" in grouped
        assert len(grouped["Work"]) == 2
        assert len(grouped["Personal"]) == 1
        
        # Verify all emails are present
        all_grouped_emails = []
        for category_emails in grouped.values():
            all_grouped_emails.extend(category_emails)
        assert len(all_grouped_emails) == 3
        assert set(e.id for e in all_grouped_emails) == {"1", "2", "3"}
    
    def test_group_emails_empty_list(self):
        """Test grouping an empty list of emails."""
        emails = []
        grouped = group_emails_by_category(emails)
        
        assert len(grouped) == 0
        assert grouped == {}
    
    def test_group_emails_all_emails_included_once(self):
        """Test that all emails are included exactly once."""
        emails = [
            ProcessedEmail(
                id=str(i),
                sender=f"test{i}@example.com",
                sender_name=f"Test User {i}",
                subject=f"Subject {i}",
                body=f"Body {i}",
                date=datetime.now(),
                category=["Work", "Personal", "Urgent"][i % 3],
                summary=f"Summary {i}"
            )
            for i in range(10)
        ]
        
        grouped = group_emails_by_category(emails)
        
        # Count total emails in grouped result
        total_grouped = sum(len(category_emails) for category_emails in grouped.values())
        assert total_grouped == len(emails)
        
        # Verify each email appears exactly once
        all_ids = []
        for category_emails in grouped.values():
            all_ids.extend(e.id for e in category_emails)
        
        assert len(all_ids) == len(set(all_ids))  # No duplicates
        assert set(all_ids) == set(e.id for e in emails)  # All original emails present
