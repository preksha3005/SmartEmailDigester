"""
Unit tests for DigestGenerator class.

Tests the core functionality of digest generation and file output.
"""

import pytest
import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.backend.digest_generator import DigestGenerator, DigestGeneratorError
from src.backend.models import ProcessedEmail, Digest


@pytest.fixture
def temp_output_dir():
    """Create a temporary output directory for tests."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    # Cleanup after test
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def digest_generator(temp_output_dir):
    """Create a DigestGenerator instance with temp directory."""
    return DigestGenerator(output_dir=temp_output_dir)


@pytest.fixture
def sample_emails():
    """Create sample processed emails for testing."""
    return [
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
            sender="friend@example.com",
            sender_name="Friend Name",
            subject="Weekend Plans",
            body="Want to hang out this weekend?",
            date=datetime(2024, 12, 6, 11, 0, 0),
            category="Personal",
            summary="Invitation to hang out this weekend."
        ),
        ProcessedEmail(
            id="3",
            sender="urgent@company.com",
            sender_name="Urgent Sender",
            subject="URGENT: Server Down",
            body="The production server is down!",
            date=datetime(2024, 12, 6, 12, 0, 0),
            category="Urgent",
            summary="Production server is experiencing downtime."
        ),
        ProcessedEmail(
            id="4",
            sender="newsletter@news.com",
            sender_name="Newsletter",
            subject="Weekly Newsletter",
            body="Here's this week's newsletter...",
            date=datetime(2024, 12, 6, 13, 0, 0),
            category="Newsletters",
            summary="Weekly newsletter with latest updates."
        ),
    ]


class TestDigestGeneratorInit:
    """Test DigestGenerator initialization."""
    
    def test_init_default_directory(self):
        """Test initialization with default directory."""
        generator = DigestGenerator()
        # Security validator resolves to absolute path
        assert generator.output_dir == Path("digest").resolve()
    
    def test_init_custom_directory(self, temp_output_dir):
        """Test initialization with custom directory."""
        generator = DigestGenerator(output_dir=temp_output_dir)
        # Security validator resolves to absolute path
        assert generator.output_dir == Path(temp_output_dir).resolve()


class TestDigestGeneration:
    """Test digest generation functionality."""
    
    def test_generate_digest_basic(self, digest_generator, sample_emails):
        """Test basic digest generation."""
        digest = digest_generator.generate_digest(sample_emails)
        
        # Verify basic properties
        assert isinstance(digest, Digest)
        assert digest.total_emails == 4
        assert digest.urgent_count == 1
        assert len(digest.categories) == 4
        assert set(digest.categories) == {"Work", "Personal", "Urgent", "Newsletters"}
    
    def test_generate_digest_empty_list(self, digest_generator):
        """Test digest generation with empty email list."""
        digest = digest_generator.generate_digest([])
        
        assert digest.total_emails == 0
        assert digest.urgent_count == 0
        assert len(digest.categories) == 0
        assert len(digest.emails_by_category) == 0
    
    def test_generate_digest_category_grouping(self, digest_generator, sample_emails):
        """Test that emails are correctly grouped by category."""
        digest = digest_generator.generate_digest(sample_emails)
        
        # Verify grouping
        assert len(digest.emails_by_category["Work"]) == 1
        assert len(digest.emails_by_category["Personal"]) == 1
        assert len(digest.emails_by_category["Urgent"]) == 1
        assert len(digest.emails_by_category["Newsletters"]) == 1
        
        # Verify correct emails in each category
        assert digest.emails_by_category["Work"][0].subject == "Q4 Planning"
        assert digest.emails_by_category["Personal"][0].subject == "Weekend Plans"
        assert digest.emails_by_category["Urgent"][0].subject == "URGENT: Server Down"
    
    def test_generate_digest_statistics(self, digest_generator, sample_emails):
        """Test that category statistics are correctly calculated."""
        digest = digest_generator.generate_digest(sample_emails)
        
        # Verify stats exist for all categories
        assert len(digest.stats) == 4
        
        # Verify percentages sum to 100 (or close due to rounding)
        total_percentage = sum(stat.percentage for stat in digest.stats)
        assert 99.0 <= total_percentage <= 100.0
        
        # Verify individual stats
        stats_by_category = {stat.category: stat for stat in digest.stats}
        assert stats_by_category["Work"].count == 1
        assert stats_by_category["Work"].percentage == 25.0


class TestJSONOutput:
    """Test JSON file output functionality."""
    
    def test_save_json_basic(self, digest_generator, sample_emails, temp_output_dir):
        """Test basic JSON file saving."""
        digest = digest_generator.generate_digest(sample_emails)
        filepath = digest_generator.save_json(digest)
        
        # Verify file exists
        assert Path(filepath).exists()
        assert filepath.endswith('.json')
        
        # Verify file is in correct directory
        assert str(temp_output_dir) in filepath
    
    def test_save_json_content(self, digest_generator, sample_emails, temp_output_dir):
        """Test that JSON content is valid and complete."""
        digest = digest_generator.generate_digest(sample_emails)
        filepath = digest_generator.save_json(digest)
        
        # Read and parse JSON
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Verify structure
        assert data["total_emails"] == 4
        assert data["urgent_count"] == 1
        assert len(data["categories"]) == 4
        assert "emails_by_category" in data
        assert "stats" in data
    
    def test_save_json_custom_filename(self, digest_generator, sample_emails, temp_output_dir):
        """Test saving JSON with custom filename."""
        digest = digest_generator.generate_digest(sample_emails)
        filepath = digest_generator.save_json(digest, filename="custom_digest")
        
        assert "custom_digest.json" in filepath
        assert Path(filepath).exists()
    
    def test_save_json_creates_directory(self, sample_emails):
        """Test that save_json creates output directory if it doesn't exist."""
        with tempfile.TemporaryDirectory() as temp_dir:
            non_existent_dir = Path(temp_dir) / "new_digest_dir"
            generator = DigestGenerator(output_dir=str(non_existent_dir))
            
            digest = generator.generate_digest(sample_emails)
            filepath = generator.save_json(digest)
            
            # Verify directory was created
            assert non_existent_dir.exists()
            assert Path(filepath).exists()


class TestMarkdownOutput:
    """Test Markdown file output functionality."""
    
    def test_save_markdown_basic(self, digest_generator, sample_emails, temp_output_dir):
        """Test basic Markdown file saving."""
        digest = digest_generator.generate_digest(sample_emails)
        filepath = digest_generator.save_markdown(digest)
        
        # Verify file exists
        assert Path(filepath).exists()
        assert filepath.endswith('.md')
        
        # Verify file is in correct directory
        assert str(temp_output_dir) in filepath
    
    def test_save_markdown_content(self, digest_generator, sample_emails, temp_output_dir):
        """Test that Markdown content is properly formatted."""
        digest = digest_generator.generate_digest(sample_emails)
        filepath = digest_generator.save_markdown(digest)
        
        # Read Markdown content
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verify key sections exist
        assert "# Email Digest" in content
        assert "## Summary" in content
        assert "## Category Distribution" in content
        assert "## Emails by Category" in content
        
        # Verify email details are present
        assert "Q4 Planning" in content
        assert "Weekend Plans" in content
        assert "URGENT: Server Down" in content
        
        # Verify statistics are present
        assert "**Total Emails:** 4" in content
        assert "**Urgent Emails:** 1" in content
    
    def test_save_markdown_custom_filename(self, digest_generator, sample_emails, temp_output_dir):
        """Test saving Markdown with custom filename."""
        digest = digest_generator.generate_digest(sample_emails)
        filepath = digest_generator.save_markdown(digest, filename="custom_digest")
        
        assert "custom_digest.md" in filepath
        assert Path(filepath).exists()
    
    def test_save_markdown_creates_directory(self, sample_emails):
        """Test that save_markdown creates output directory if it doesn't exist."""
        with tempfile.TemporaryDirectory() as temp_dir:
            non_existent_dir = Path(temp_dir) / "new_digest_dir"
            generator = DigestGenerator(output_dir=str(non_existent_dir))
            
            digest = generator.generate_digest(sample_emails)
            filepath = generator.save_markdown(digest)
            
            # Verify directory was created
            assert non_existent_dir.exists()
            assert Path(filepath).exists()


class TestFilenameGeneration:
    """Test filename generation with timestamps."""
    
    def test_json_filename_has_timestamp(self, digest_generator, sample_emails):
        """Test that JSON filename includes timestamp."""
        digest = digest_generator.generate_digest(sample_emails)
        filepath = digest_generator.save_json(digest)
        
        # Verify filename format: digest_YYYYMMDD_HHMMSS.json
        filename = Path(filepath).name
        assert filename.startswith("digest_")
        assert filename.endswith(".json")
        assert len(filename) == len("digest_YYYYMMDD_HHMMSS.json")
    
    def test_markdown_filename_has_timestamp(self, digest_generator, sample_emails):
        """Test that Markdown filename includes timestamp."""
        digest = digest_generator.generate_digest(sample_emails)
        filepath = digest_generator.save_markdown(digest)
        
        # Verify filename format: digest_YYYYMMDD_HHMMSS.md
        filename = Path(filepath).name
        assert filename.startswith("digest_")
        assert filename.endswith(".md")
        assert len(filename) == len("digest_YYYYMMDD_HHMMSS.md")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
