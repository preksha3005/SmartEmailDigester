"""
Integration tests for LLM classifier module.

Note: These tests demonstrate the API but don't make real API calls.
To test with real API calls, set a valid OPENAI_API_KEY environment variable.
"""

import pytest
from datetime import datetime
from src.backend.models import RawEmail, ProcessedEmail
from src.backend.llm_classifier import LLMClassifier, group_emails_by_category


class TestLLMClassifierIntegration:
    """Integration tests for LLMClassifier."""
    
    def test_classifier_initialization(self):
        """Test that classifier can be initialized with config."""
        classifier = LLMClassifier(
            api_key="test-key",
            model="gpt-4",
            temperature=0.3,
            max_tokens=150
        )
        
        assert classifier.model == "gpt-4"
        assert classifier.temperature == 0.3
        assert classifier.max_tokens == 150
        assert classifier.DEFAULT_CATEGORY == "Uncategorized"
    
    def test_classification_prompt_creation(self):
        """Test that classification prompts are created correctly."""
        classifier = LLMClassifier(api_key="test-key")
        
        email = RawEmail(
            id="test-1",
            sender="boss@company.com",
            sender_name="Boss Name",
            subject="Q4 Planning Meeting",
            body="We need to discuss Q4 planning. Meeting on Friday at 2pm.",
            date=datetime.now()
        )
        
        prompt = classifier._create_classification_prompt(email)
        
        assert "boss@company.com" in prompt
        assert "Boss Name" in prompt
        assert "Q4 Planning Meeting" in prompt
        assert "Categories:" in prompt
        assert "Work" in prompt
        assert "Personal" in prompt
    
    def test_prompt_truncates_long_body(self):
        """Test that long email bodies are truncated in prompts."""
        classifier = LLMClassifier(api_key="test-key")
        
        # Create email with very long body
        long_body = "A" * 1000
        email = RawEmail(
            id="test-1",
            sender="test@example.com",
            sender_name="Test User",
            subject="Test Subject",
            body=long_body,
            date=datetime.now()
        )
        
        prompt = classifier._create_classification_prompt(email)
        
        # Prompt should not contain the full 1000 character body
        assert len(prompt) < len(long_body) + 500
        # Should contain truncated version (first 500 chars)
        assert "A" * 500 in prompt


class TestEmailGroupingIntegration:
    """Integration tests for email grouping with full workflow."""
    
    def test_full_grouping_workflow(self):
        """Test complete workflow of creating and grouping processed emails."""
        # Create some processed emails
        emails = [
            ProcessedEmail(
                id="1",
                sender="work@company.com",
                sender_name="Work Contact",
                subject="Project Update",
                body="Project is on track",
                date=datetime.now(),
                category="Work",
                summary="Project update indicating everything is on track"
            ),
            ProcessedEmail(
                id="2",
                sender="friend@personal.com",
                sender_name="Friend",
                subject="Dinner plans",
                body="Want to grab dinner?",
                date=datetime.now(),
                category="Personal",
                summary="Friend asking about dinner plans"
            ),
            ProcessedEmail(
                id="3",
                sender="newsletter@news.com",
                sender_name="Newsletter",
                subject="Weekly digest",
                body="Here's your weekly news",
                date=datetime.now(),
                category="Newsletters",
                summary="Weekly newsletter digest"
            ),
            ProcessedEmail(
                id="4",
                sender="urgent@company.com",
                sender_name="Manager",
                subject="URGENT: Server down",
                body="Production server is down!",
                date=datetime.now(),
                category="Urgent",
                summary="Production server outage requiring immediate attention"
            )
        ]
        
        # Group emails
        grouped = group_emails_by_category(emails)
        
        # Verify grouping
        assert len(grouped) == 4
        assert all(cat in grouped for cat in ["Work", "Personal", "Newsletters", "Urgent"])
        assert len(grouped["Work"]) == 1
        assert len(grouped["Personal"]) == 1
        assert len(grouped["Newsletters"]) == 1
        assert len(grouped["Urgent"]) == 1
        
        # Verify email content
        assert grouped["Work"][0].subject == "Project Update"
        assert grouped["Personal"][0].subject == "Dinner plans"
        assert grouped["Newsletters"][0].subject == "Weekly digest"
        assert grouped["Urgent"][0].subject == "URGENT: Server down"
