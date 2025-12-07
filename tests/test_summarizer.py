"""
Unit tests for Summarizer module.
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from src.backend.models import RawEmail
from src.backend.summarizer import Summarizer


class TestSummarizer:
    """Test the Summarizer class."""
    
    @pytest.fixture
    def sample_email(self):
        """Create a sample email for testing."""
        return RawEmail(
            id="test_123",
            sender="sender@example.com",
            sender_name="John Doe",
            subject="Important Meeting Tomorrow",
            body="Hi team, we have an important meeting scheduled for tomorrow at 2pm. Please review the Q4 budget proposals before the meeting. Thanks!",
            date=datetime.now()
        )
    
    @pytest.fixture
    def summarizer(self):
        """Create a Summarizer instance with mocked OpenAI client."""
        with patch('src.backend.summarizer.OpenAI') as mock_openai:
            summarizer = Summarizer(api_key="test_key", model="gpt-4")
            summarizer.client = mock_openai.return_value
            # Mock the base_url attribute for security validation
            summarizer.client.base_url = MagicMock()
            summarizer.client.base_url.unicode_string.return_value = "https://api.openai.com/v1"
            return summarizer
    
    def test_initialization(self):
        """Test Summarizer initialization."""
        with patch('src.backend.summarizer.OpenAI') as mock_openai:
            summarizer = Summarizer(
                api_key="test_api_key",
                model="gpt-4",
                temperature=0.5,
                max_tokens=200
            )
            
            assert summarizer.model == "gpt-4"
            assert summarizer.temperature == 0.5
            assert summarizer.max_tokens == 200
            # Security validator adds base_url parameter
            mock_openai.assert_called_once_with(
                api_key="test_api_key",
                base_url="https://api.openai.com/v1"
            )
    
    def test_create_summarization_prompt(self, summarizer, sample_email):
        """Test prompt creation for summarization."""
        prompt = summarizer._create_summarization_prompt(sample_email)
        
        assert "Summarize the following email" in prompt
        assert "max 100 words" in prompt
        assert sample_email.sender_name in prompt
        assert sample_email.sender in prompt
        assert sample_email.subject in prompt
        assert sample_email.body in prompt
    
    def test_get_fallback_summary_short_body(self, summarizer):
        """Test fallback summary with short email body."""
        email = RawEmail(
            id="test_1",
            sender="test@example.com",
            sender_name="Test User",
            subject="Test",
            body="Short body",
            date=datetime.now()
        )
        
        fallback = summarizer._get_fallback_summary(email)
        assert fallback == "Short body"
    
    def test_get_fallback_summary_long_body(self, summarizer):
        """Test fallback summary with long email body."""
        long_body = "a" * 200
        email = RawEmail(
            id="test_1",
            sender="test@example.com",
            sender_name="Test User",
            subject="Test",
            body=long_body,
            date=datetime.now()
        )
        
        fallback = summarizer._get_fallback_summary(email)
        assert len(fallback) == 100
        assert fallback == "a" * 100
    
    def test_enforce_word_limit_under_limit(self, summarizer):
        """Test word limit enforcement when summary is under limit."""
        summary = "This is a short summary with only ten words here."
        result = summarizer._enforce_word_limit(summary)
        assert result == summary
    
    def test_enforce_word_limit_over_limit(self, summarizer):
        """Test word limit enforcement when summary exceeds limit."""
        # Create a summary with 120 words
        words = ["word"] * 120
        summary = " ".join(words)
        
        result = summarizer._enforce_word_limit(summary)
        result_words = result.split()
        
        assert len(result_words) == 100
        assert result == " ".join(["word"] * 100)
    
    def test_summarize_email_success(self, summarizer, sample_email):
        """Test successful email summarization."""
        # Mock the OpenAI API response
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Meeting tomorrow at 2pm. Review Q4 budget proposals beforehand."
        summarizer.client.chat.completions.create.return_value = mock_response
        
        summary = summarizer.summarize_email(sample_email)
        
        assert summary == "Meeting tomorrow at 2pm. Review Q4 budget proposals beforehand."
        summarizer.client.chat.completions.create.assert_called_once()
        
        # Verify the call arguments
        call_args = summarizer.client.chat.completions.create.call_args
        assert call_args.kwargs['model'] == "gpt-4"
        assert call_args.kwargs['temperature'] == 0.3
        assert call_args.kwargs['max_tokens'] == 150
    
    def test_summarize_email_with_word_limit_enforcement(self, summarizer, sample_email):
        """Test that summaries exceeding word limit are truncated."""
        # Mock response with 120 words
        long_summary = " ".join(["word"] * 120)
        mock_response = MagicMock()
        mock_response.choices[0].message.content = long_summary
        summarizer.client.chat.completions.create.return_value = mock_response
        
        summary = summarizer.summarize_email(sample_email)
        
        words = summary.split()
        assert len(words) == 100
    
    def test_summarize_email_api_error_fallback(self, summarizer, sample_email):
        """Test fallback to body preview on API error."""
        from openai import OpenAIError
        
        # Mock API error
        summarizer.client.chat.completions.create.side_effect = OpenAIError("API Error")
        
        summary = summarizer.summarize_email(sample_email)
        
        # Should return first 100 chars of body
        assert summary == sample_email.body[:100]
    
    def test_summarize_email_unexpected_error_fallback(self, summarizer, sample_email):
        """Test fallback to body preview on unexpected error."""
        # Mock unexpected error
        summarizer.client.chat.completions.create.side_effect = Exception("Unexpected error")
        
        summary = summarizer.summarize_email(sample_email)
        
        # Should return first 100 chars of body
        assert summary == sample_email.body[:100]
    
    def test_summarize_batch_empty_list(self, summarizer):
        """Test batch summarization with empty list."""
        summaries = summarizer.summarize_batch([])
        assert summaries == []
    
    def test_summarize_batch_single_email(self, summarizer, sample_email):
        """Test batch summarization with single email."""
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "Test summary"
        summarizer.client.chat.completions.create.return_value = mock_response
        
        summaries = summarizer.summarize_batch([sample_email])
        
        assert len(summaries) == 1
        assert summaries[0] == "Test summary"
    
    def test_summarize_batch_multiple_emails(self, summarizer):
        """Test batch summarization with multiple emails."""
        emails = [
            RawEmail(
                id=f"test_{i}",
                sender=f"sender{i}@example.com",
                sender_name=f"Sender {i}",
                subject=f"Subject {i}",
                body=f"Body content {i}",
                date=datetime.now()
            )
            for i in range(3)
        ]
        
        # Mock responses
        def mock_create(*args, **kwargs):
            mock_response = MagicMock()
            mock_response.choices[0].message.content = f"Summary for email"
            return mock_response
        
        summarizer.client.chat.completions.create.side_effect = mock_create
        
        summaries = summarizer.summarize_batch(emails, max_workers=2)
        
        assert len(summaries) == 3
        assert all(summary == "Summary for email" for summary in summaries)
    
    def test_summarize_batch_preserves_order(self, summarizer):
        """Test that batch summarization preserves email order."""
        emails = [
            RawEmail(
                id=f"test_{i}",
                sender=f"sender{i}@example.com",
                sender_name=f"Sender {i}",
                subject=f"Subject {i}",
                body=f"Body content {i}",
                date=datetime.now()
            )
            for i in range(5)
        ]
        
        # Mock responses with identifiable content
        call_count = [0]
        
        def mock_create(*args, **kwargs):
            mock_response = MagicMock()
            # Extract email info from the prompt to create unique summaries
            prompt = kwargs['messages'][1]['content']
            if 'Subject 0' in prompt:
                mock_response.choices[0].message.content = "Summary 0"
            elif 'Subject 1' in prompt:
                mock_response.choices[0].message.content = "Summary 1"
            elif 'Subject 2' in prompt:
                mock_response.choices[0].message.content = "Summary 2"
            elif 'Subject 3' in prompt:
                mock_response.choices[0].message.content = "Summary 3"
            elif 'Subject 4' in prompt:
                mock_response.choices[0].message.content = "Summary 4"
            else:
                mock_response.choices[0].message.content = "Summary unknown"
            return mock_response
        
        summarizer.client.chat.completions.create.side_effect = mock_create
        
        summaries = summarizer.summarize_batch(emails, max_workers=3)
        
        assert len(summaries) == 5
        assert summaries[0] == "Summary 0"
        assert summaries[1] == "Summary 1"
        assert summaries[2] == "Summary 2"
        assert summaries[3] == "Summary 3"
        assert summaries[4] == "Summary 4"
    
    def test_summarize_batch_handles_individual_failures(self, summarizer):
        """Test that batch summarization handles individual email failures."""
        emails = [
            RawEmail(
                id=f"test_{i}",
                sender=f"sender{i}@example.com",
                sender_name=f"Sender {i}",
                subject=f"Subject {i}",
                body=f"Body content {i}",
                date=datetime.now()
            )
            for i in range(3)
        ]
        
        # Mock: first succeeds, second fails, third succeeds
        call_count = [0]
        
        def mock_create(*args, **kwargs):
            prompt = kwargs['messages'][1]['content']
            mock_response = MagicMock()
            
            if 'Subject 1' in prompt:
                # Simulate failure for second email
                from openai import OpenAIError
                raise OpenAIError("API Error")
            else:
                mock_response.choices[0].message.content = "Success summary"
            
            return mock_response
        
        summarizer.client.chat.completions.create.side_effect = mock_create
        
        summaries = summarizer.summarize_batch(emails, max_workers=2)
        
        assert len(summaries) == 3
        assert summaries[0] == "Success summary"
        assert summaries[1] == emails[1].body[:100]  # Fallback for failed email
        assert summaries[2] == "Success summary"
