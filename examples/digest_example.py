"""
Example usage of DigestGenerator.

This script demonstrates how to use the DigestGenerator to create
email digests from processed emails.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datetime import datetime
from src.backend.digest_generator import DigestGenerator
from src.backend.models import ProcessedEmail


def main():
    """Demonstrate digest generation."""
    
    # Create sample processed emails
    emails = [
        ProcessedEmail(
            id="1",
            sender="boss@company.com",
            sender_name="Boss Name",
            subject="Q4 Planning Meeting",
            body="Let's discuss Q4 planning in detail...",
            date=datetime(2024, 12, 6, 9, 15, 0),
            category="Work",
            summary="Meeting scheduled for Q4 planning on Friday at 2pm. Please prepare budget proposals."
        ),
        ProcessedEmail(
            id="2",
            sender="friend@example.com",
            sender_name="John Doe",
            subject="Weekend Plans",
            body="Hey, want to grab coffee this weekend?",
            date=datetime(2024, 12, 6, 10, 30, 0),
            category="Personal",
            summary="Invitation to meet for coffee this weekend."
        ),
        ProcessedEmail(
            id="3",
            sender="urgent@company.com",
            sender_name="IT Department",
            subject="URGENT: Server Maintenance",
            body="Critical server maintenance required immediately...",
            date=datetime(2024, 12, 6, 11, 45, 0),
            category="Urgent",
            summary="Immediate server maintenance required. Downtime expected for 2 hours."
        ),
        ProcessedEmail(
            id="4",
            sender="newsletter@tech.com",
            sender_name="Tech Newsletter",
            subject="Weekly Tech Digest",
            body="Here are this week's top tech stories...",
            date=datetime(2024, 12, 6, 8, 0, 0),
            category="Newsletters",
            summary="Weekly roundup of technology news and trends."
        ),
        ProcessedEmail(
            id="5",
            sender="promo@store.com",
            sender_name="Online Store",
            subject="50% Off Sale - Today Only!",
            body="Don't miss our biggest sale of the year...",
            date=datetime(2024, 12, 6, 7, 30, 0),
            category="Promotions",
            summary="Limited time sale with 50% discount on selected items."
        ),
    ]
    
    print("=" * 60)
    print("Digest Generator Example")
    print("=" * 60)
    print()
    
    # Initialize generator
    print("Initializing DigestGenerator...")
    generator = DigestGenerator(output_dir="digest")
    print(f"Output directory: {generator.output_dir}")
    print()
    
    # Generate digest
    print(f"Generating digest from {len(emails)} emails...")
    digest = generator.generate_digest(emails)
    print()
    
    # Display digest summary
    print("Digest Summary:")
    print(f"  - Total Emails: {digest.total_emails}")
    print(f"  - Urgent Emails: {digest.urgent_count}")
    print(f"  - Categories: {', '.join(digest.categories)}")
    print(f"  - Generated: {digest.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Display category statistics
    print("Category Distribution:")
    for stat in digest.stats:
        print(f"  - {stat.category}: {stat.count} emails ({stat.percentage}%)")
    print()
    
    # Save as JSON
    print("Saving digest as JSON...")
    json_path = generator.save_json(digest)
    print(f"  ✓ Saved to: {json_path}")
    print()
    
    # Save as Markdown
    print("Saving digest as Markdown...")
    md_path = generator.save_markdown(digest)
    print(f"  ✓ Saved to: {md_path}")
    print()
    
    print("=" * 60)
    print("Digest generation complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
