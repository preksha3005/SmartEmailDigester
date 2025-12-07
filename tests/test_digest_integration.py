"""
Integration test for digest generation workflow.

Tests the complete flow from processed emails to digest files.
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

from src.backend.digest_generator import DigestGenerator
from src.backend.models import ProcessedEmail


@pytest.fixture
def temp_output_dir():
    """Create a temporary output directory for tests."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


def test_complete_digest_workflow(temp_output_dir):
    """Test the complete workflow: generate digest -> save JSON -> save Markdown."""
    # Create sample emails
    emails = [
        ProcessedEmail(
            id="1",
            sender="work@company.com",
            sender_name="Work Contact",
            subject="Project Update",
            body="Here's the project update...",
            date=datetime(2024, 12, 6, 10, 0, 0),
            category="Work",
            summary="Project status update for Q4."
        ),
        ProcessedEmail(
            id="2",
            sender="urgent@company.com",
            sender_name="Urgent Contact",
            subject="URGENT: Action Required",
            body="Please take immediate action...",
            date=datetime(2024, 12, 6, 11, 0, 0),
            category="Urgent",
            summary="Immediate action required on critical issue."
        ),
    ]
    
    # Initialize generator
    generator = DigestGenerator(output_dir=temp_output_dir)
    
    # Generate digest
    digest = generator.generate_digest(emails)
    
    # Verify digest properties
    assert digest.total_emails == 2
    assert digest.urgent_count == 1
    assert len(digest.categories) == 2
    assert "Work" in digest.categories
    assert "Urgent" in digest.categories
    
    # Save as JSON
    json_path = generator.save_json(digest)
    assert Path(json_path).exists()
    
    # Verify JSON content
    with open(json_path, 'r', encoding='utf-8') as f:
        json_data = json.load(f)
    assert json_data["total_emails"] == 2
    assert json_data["urgent_count"] == 1
    
    # Save as Markdown
    md_path = generator.save_markdown(digest)
    assert Path(md_path).exists()
    
    # Verify Markdown content
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()
    assert "# Email Digest" in md_content
    assert "Project Update" in md_content
    assert "URGENT: Action Required" in md_content
    
    # Verify both files have matching timestamps in filenames
    json_filename = Path(json_path).stem
    md_filename = Path(md_path).stem
    assert json_filename == md_filename


def test_digest_with_multiple_categories(temp_output_dir):
    """Test digest generation with emails in multiple categories."""
    emails = [
        ProcessedEmail(
            id=str(i),
            sender=f"sender{i}@example.com",
            sender_name=f"Sender {i}",
            subject=f"Email {i}",
            body=f"Body {i}",
            date=datetime(2024, 12, 6, 10 + i, 0, 0),
            category=category,
            summary=f"Summary {i}"
        )
        for i, category in enumerate([
            "Work", "Personal", "Newsletters", "Promotions", "Urgent", "Low Priority"
        ])
    ]
    
    generator = DigestGenerator(output_dir=temp_output_dir)
    digest = generator.generate_digest(emails)
    
    # Verify all categories are present
    assert len(digest.categories) == 6
    assert digest.total_emails == 6
    assert digest.urgent_count == 1
    
    # Verify stats
    assert len(digest.stats) == 6
    for stat in digest.stats:
        assert stat.count == 1
        assert stat.percentage == pytest.approx(16.7, abs=0.1)
    
    # Save and verify files
    json_path = generator.save_json(digest)
    md_path = generator.save_markdown(digest)
    
    assert Path(json_path).exists()
    assert Path(md_path).exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
