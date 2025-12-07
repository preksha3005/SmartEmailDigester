"""
Data models for Inbox Whisperer backend.

This module defines Pydantic models for email data structures and digest generation.
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import List, Dict, ClassVar


class RawEmail(BaseModel):
    """Email as fetched from IMAP server."""
    
    id: str = Field(..., description="Unique email identifier")
    sender: EmailStr = Field(..., description="Sender email address")
    sender_name: str = Field(..., description="Sender display name")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Email body content")
    date: datetime = Field(..., description="Email timestamp")
    
    @field_validator('sender_name', 'subject', 'body')
    @classmethod
    def validate_not_empty(cls, v: str, info) -> str:
        """Ensure string fields are not empty."""
        if not v or not v.strip():
            raise ValueError(f"{info.field_name} cannot be empty")
        return v


class ProcessedEmail(BaseModel):
    """Email after classification and summarization."""
    
    id: str = Field(..., description="Unique email identifier")
    sender: EmailStr = Field(..., description="Sender email address")
    sender_name: str = Field(..., description="Sender display name")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Email body content")
    date: datetime = Field(..., description="Email timestamp")
    category: str = Field(..., description="Assigned category")
    summary: str = Field(..., description="Email summary")
    
    # Valid categories as defined in requirements
    VALID_CATEGORIES: ClassVar[set] = {
        "Work",
        "Personal",
        "Newsletters",
        "Promotions",
        "Urgent",
        "Low Priority",
        "Uncategorized"
    }
    
    @field_validator('category')
    @classmethod
    def validate_category(cls, v: str) -> str:
        """Ensure category is one of the predefined valid categories."""
        if v not in cls.VALID_CATEGORIES:
            raise ValueError(
                f"Category must be one of {cls.VALID_CATEGORIES}, got '{v}'"
            )
        return v
    
    @field_validator('summary')
    @classmethod
    def validate_summary_not_empty(cls, v: str) -> str:
        """Ensure summary is not empty."""
        if not v or not v.strip():
            raise ValueError("Summary cannot be empty")
        return v


class CategoryStats(BaseModel):
    """Statistics for a single category."""
    
    category: str = Field(..., description="Category name")
    count: int = Field(..., ge=0, description="Number of emails in category")
    percentage: float = Field(..., ge=0.0, le=100.0, description="Percentage of total emails")
    
    @field_validator('category')
    @classmethod
    def validate_category(cls, v: str) -> str:
        """Ensure category is valid."""
        if v not in ProcessedEmail.VALID_CATEGORIES:
            raise ValueError(
                f"Category must be one of {ProcessedEmail.VALID_CATEGORIES}, got '{v}'"
            )
        return v


class Digest(BaseModel):
    """Complete email digest."""
    
    timestamp: datetime = Field(..., description="Digest generation timestamp")
    total_emails: int = Field(..., ge=0, description="Total number of emails")
    urgent_count: int = Field(..., ge=0, description="Number of urgent emails")
    categories: List[str] = Field(..., description="List of categories present")
    emails_by_category: Dict[str, List[ProcessedEmail]] = Field(
        ..., 
        description="Emails grouped by category"
    )
    stats: List[CategoryStats] = Field(..., description="Category statistics")
    
    @field_validator('urgent_count')
    @classmethod
    def validate_urgent_count(cls, v: int, info) -> int:
        """Ensure urgent count doesn't exceed total emails."""
        # Note: total_emails validation happens after this in Pydantic v2
        # We'll do a model-level validation in model_validator
        return v
    
    @field_validator('categories')
    @classmethod
    def validate_categories_not_empty(cls, v: List[str]) -> List[str]:
        """Ensure categories list is not empty when there are emails."""
        # This will be further validated in model_validator
        return v
    
    def model_post_init(self, __context) -> None:
        """Perform cross-field validation after model initialization."""
        # Validate urgent_count <= total_emails
        if self.urgent_count > self.total_emails:
            raise ValueError(
                f"urgent_count ({self.urgent_count}) cannot exceed "
                f"total_emails ({self.total_emails})"
            )
        
        # Validate that if total_emails > 0, we have categories
        if self.total_emails > 0 and not self.categories:
            raise ValueError("categories cannot be empty when total_emails > 0")
        
        # Validate that all categories in the list are valid
        for cat in self.categories:
            if cat not in ProcessedEmail.VALID_CATEGORIES:
                raise ValueError(
                    f"Invalid category '{cat}' in categories list. "
                    f"Must be one of {ProcessedEmail.VALID_CATEGORIES}"
                )
        
        # Validate that emails_by_category keys match categories list
        if set(self.emails_by_category.keys()) != set(self.categories):
            raise ValueError(
                "emails_by_category keys must match categories list"
            )
        
        # Validate that sum of emails matches total_emails
        total_in_categories = sum(
            len(emails) for emails in self.emails_by_category.values()
        )
        if total_in_categories != self.total_emails:
            raise ValueError(
                f"Sum of emails in categories ({total_in_categories}) "
                f"must equal total_emails ({self.total_emails})"
            )
        
        # Validate stats match the actual data
        if len(self.stats) != len(self.categories):
            raise ValueError(
                f"Number of stats ({len(self.stats)}) must match "
                f"number of categories ({len(self.categories)})"
            )
