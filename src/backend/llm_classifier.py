"""
LLM-based email classification module.

This module provides functionality to classify emails into predefined categories
using a Large Language Model API (OpenAI or Ollama).
"""

import logging
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI, OpenAIError
from .models import RawEmail, ProcessedEmail
from .security import HTTPSValidator, get_auditor

logger = logging.getLogger(__name__)


class LLMClassifier:
    """
    Classifier that uses LLM to categorize emails into predefined categories.
    
    Categories: Work, Personal, Newsletters, Promotions, Urgent, Low Priority
    
    Supports both OpenAI and Ollama (local) models.
    """
    
    # Predefined categories as per requirements
    VALID_CATEGORIES = ProcessedEmail.VALID_CATEGORIES
    DEFAULT_CATEGORY = "Uncategorized"
    
    def __init__(self, api_key: str = "ollama", model: str = "gpt-4", temperature: float = 0.3, max_tokens: int = 150, base_url: Optional[str] = None):
        """
        Initialize the LLM classifier.
        
        Args:
            api_key: OpenAI API key or "ollama" for local Ollama (default: "ollama")
            model: Model name to use (default: gpt-4, or llama3.2 for Ollama)
            temperature: Sampling temperature (default: 0.3)
            max_tokens: Maximum tokens in response (default: 150)
            base_url: Custom base URL (for Ollama: http://localhost:11434/v1)
        """
        # Detect if using Ollama
        self.use_ollama = api_key == "ollama" or (base_url and "localhost" in base_url)
        
        if self.use_ollama:
            # Ollama setup - runs locally, no API key needed
            base_url = base_url or "http://localhost:11434/v1"
            self.client = OpenAI(api_key="ollama", base_url=base_url)
            self.auditor = None  # No auditing for local Ollama
            logger.info(f"Initialized LLMClassifier with Ollama model: {model} (local)")
        else:
            # OpenAI setup - validate HTTPS encryption
            base_url = base_url or HTTPSValidator.get_openai_base_url()
            self.client = OpenAI(api_key=api_key, base_url=base_url)
            self.auditor = get_auditor()
            logger.info(f"Initialized LLMClassifier with OpenAI model: {model} (HTTPS validated)")
        
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
    
    def _create_classification_prompt(self, email: RawEmail) -> str:
        """
        Create the classification prompt for the LLM.
        
        Args:
            email: Email to classify
            
        Returns:
            Formatted prompt string
        """
        # Truncate body to avoid token limits (first 500 chars should be enough)
        body_preview = email.body[:500] if len(email.body) > 500 else email.body
        
        categories_list = ", ".join(sorted([c for c in self.VALID_CATEGORIES if c != "Uncategorized"]))
        
        prompt = f"""You are an email classification assistant. Classify the following email into exactly ONE category.

Categories: {categories_list}

Email:
From: {email.sender_name} <{email.sender}>
Subject: {email.subject}
Body: {body_preview}

Respond with only the category name, nothing else."""
        
        return prompt
    
    def classify_email(self, email: RawEmail) -> str:
        """
        Classify a single email into a category.
        
        Args:
            email: Email to classify
            
        Returns:
            Category name (one of VALID_CATEGORIES)
            Falls back to DEFAULT_CATEGORY on error
        """
        try:
            prompt = self._create_classification_prompt(email)
            
            # Validate destination and log transmission (only for OpenAI)
            if not self.use_ollama and self.auditor:
                self.auditor.validate_destination(
                    self.client.base_url.unicode_string(), 
                    'openai'
                )
                self.auditor.log_transmission(
                    'openai', 
                    'api.openai.com', 
                    'email_classification'
                )
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an email classification assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            # Extract category from response
            category = response.choices[0].message.content.strip()
            
            # Validate category
            if category in self.VALID_CATEGORIES:
                logger.debug(f"Classified email '{email.subject}' as '{category}'")
                return category
            else:
                logger.warning(
                    f"LLM returned invalid category '{category}' for email '{email.subject}'. "
                    f"Falling back to '{self.DEFAULT_CATEGORY}'"
                )
                return self.DEFAULT_CATEGORY
                
        except OpenAIError as e:
            logger.error(
                f"LLM API error while classifying email '{email.subject}': {str(e)}. "
                f"Falling back to '{self.DEFAULT_CATEGORY}'"
            )
            if not self.use_ollama and self.auditor:
                self.auditor.log_transmission(
                    'openai', 
                    'api.openai.com', 
                    'email_classification',
                    success=False
                )
            return self.DEFAULT_CATEGORY
        except Exception as e:
            logger.error(
                f"Unexpected error while classifying email '{email.subject}': {str(e)}. "
                f"Falling back to '{self.DEFAULT_CATEGORY}'"
            )
            if not self.use_ollama and self.auditor:
                self.auditor.log_transmission(
                    'openai', 
                    'api.openai.com', 
                    'email_classification',
                    success=False
                )
            return self.DEFAULT_CATEGORY
    
    def classify_batch(self, emails: List[RawEmail], max_workers: int = 5) -> List[str]:
        """
        Classify multiple emails in parallel.
        
        Args:
            emails: List of emails to classify
            max_workers: Maximum number of parallel workers (default: 5)
            
        Returns:
            List of category names in the same order as input emails
        """
        if not emails:
            return []
        
        logger.info(f"Classifying {len(emails)} emails with {max_workers} workers")
        
        # Use ThreadPoolExecutor for parallel API calls
        categories = [None] * len(emails)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all classification tasks
            future_to_index = {
                executor.submit(self.classify_email, email): idx
                for idx, email in enumerate(emails)
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_index):
                idx = future_to_index[future]
                try:
                    category = future.result()
                    categories[idx] = category
                except Exception as e:
                    logger.error(
                        f"Error processing email at index {idx}: {str(e)}. "
                        f"Using '{self.DEFAULT_CATEGORY}'"
                    )
                    categories[idx] = self.DEFAULT_CATEGORY
        
        logger.info(f"Completed classification of {len(emails)} emails")
        return categories


def group_emails_by_category(emails: List[ProcessedEmail]) -> dict[str, List[ProcessedEmail]]:
    """
    Group processed emails by their assigned category.
    
    This function ensures all emails are included exactly once in the result.
    
    Args:
        emails: List of processed emails with category assignments
        
    Returns:
        Dictionary mapping category names to lists of emails
        
    Example:
        >>> emails = [email1, email2, email3]  # email1 and email2 are "Work", email3 is "Personal"
        >>> grouped = group_emails_by_category(emails)
        >>> grouped
        {'Work': [email1, email2], 'Personal': [email3]}
    """
    grouped: dict[str, List[ProcessedEmail]] = {}
    
    for email in emails:
        category = email.category
        if category not in grouped:
            grouped[category] = []
        grouped[category].append(email)
    
    logger.debug(f"Grouped {len(emails)} emails into {len(grouped)} categories")
    
    return grouped
