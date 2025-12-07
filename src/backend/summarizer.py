"""
LLM-based email summarization module.

This module provides functionality to generate concise summaries of emails
using a Large Language Model API (OpenAI or Ollama).
"""

import logging
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI, OpenAIError
from .models import RawEmail
from .security import HTTPSValidator, get_auditor

logger = logging.getLogger(__name__)


class Summarizer:
    """
    Summarizer that uses LLM to generate concise email summaries.
    
    Summaries are limited to 100 words and focus on key information,
    action items, and deadlines.
    
    Supports both OpenAI and Ollama (local) models.
    """
    
    MAX_SUMMARY_WORDS = 100
    
    def __init__(self, api_key: str = "ollama", model: str = "gpt-4", temperature: float = 0.3, max_tokens: int = 150, base_url: Optional[str] = None):
        """
        Initialize the LLM summarizer.
        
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
            logger.info(f"Initialized Summarizer with Ollama model: {model} (local)")
        else:
            # OpenAI setup - validate HTTPS encryption
            base_url = base_url or HTTPSValidator.get_openai_base_url()
            self.client = OpenAI(api_key=api_key, base_url=base_url)
            self.auditor = get_auditor()
            logger.info(f"Initialized Summarizer with OpenAI model: {model} (HTTPS validated)")
        
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
    
    def _create_summarization_prompt(self, email: RawEmail) -> str:
        """
        Create the summarization prompt for the LLM.
        
        Args:
            email: Email to summarize
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""Summarize the following email in 2-3 sentences (max {self.MAX_SUMMARY_WORDS} words). Focus on key information, action items, and deadlines.

Email:
From: {email.sender_name} <{email.sender}>
Subject: {email.subject}
Body: {email.body}

Summary:"""
        
        return prompt
    
    def _get_fallback_summary(self, email: RawEmail) -> str:
        """
        Generate a fallback summary from the email body.
        
        Args:
            email: Email to create fallback summary for
            
        Returns:
            First 100 characters of email body
        """
        fallback = email.body[:100] if len(email.body) > 100 else email.body
        logger.debug(f"Using fallback summary for email '{email.subject}'")
        return fallback
    
    def _enforce_word_limit(self, summary: str) -> str:
        """
        Enforce the 100-word limit on a summary.
        
        Args:
            summary: Summary text to check
            
        Returns:
            Summary truncated to 100 words if necessary
        """
        words = summary.split()
        if len(words) > self.MAX_SUMMARY_WORDS:
            logger.warning(
                f"Summary exceeded {self.MAX_SUMMARY_WORDS} words ({len(words)} words). "
                f"Truncating to {self.MAX_SUMMARY_WORDS} words."
            )
            return ' '.join(words[:self.MAX_SUMMARY_WORDS])
        return summary
    
    def summarize_email(self, email: RawEmail) -> str:
        """
        Generate a summary for a single email.
        
        Args:
            email: Email to summarize
            
        Returns:
            Summary text (max 100 words)
            Falls back to first 100 chars of body on error
        """
        try:
            prompt = self._create_summarization_prompt(email)
            
            # Validate destination and log transmission (only for OpenAI)
            if not self.use_ollama and self.auditor:
                self.auditor.validate_destination(
                    self.client.base_url.unicode_string(), 
                    'openai'
                )
                self.auditor.log_transmission(
                    'openai', 
                    'api.openai.com', 
                    'email_summarization'
                )
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an email summarization assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            # Extract summary from response
            summary = response.choices[0].message.content.strip()
            
            # Enforce word limit
            summary = self._enforce_word_limit(summary)
            
            logger.debug(f"Generated summary for email '{email.subject}' ({len(summary.split())} words)")
            return summary
                
        except OpenAIError as e:
            logger.error(
                f"LLM API error while summarizing email '{email.subject}': {str(e)}. "
                f"Using fallback summary"
            )
            if not self.use_ollama and self.auditor:
                self.auditor.log_transmission(
                    'openai', 
                    'api.openai.com', 
                    'email_summarization',
                    success=False
                )
            return self._get_fallback_summary(email)
        except Exception as e:
            logger.error(
                f"Unexpected error while summarizing email '{email.subject}': {str(e)}. "
                f"Using fallback summary"
            )
            if not self.use_ollama and self.auditor:
                self.auditor.log_transmission(
                    'openai', 
                    'api.openai.com', 
                    'email_summarization',
                    success=False
                )
            return self._get_fallback_summary(email)
    
    def summarize_batch(self, emails: List[RawEmail], max_workers: int = 5) -> List[str]:
        """
        Generate summaries for multiple emails in parallel.
        
        Args:
            emails: List of emails to summarize
            max_workers: Maximum number of parallel workers (default: 5)
            
        Returns:
            List of summary texts in the same order as input emails
        """
        if not emails:
            return []
        
        logger.info(f"Summarizing {len(emails)} emails with {max_workers} workers")
        
        # Use ThreadPoolExecutor for parallel API calls
        summaries = [None] * len(emails)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all summarization tasks
            future_to_index = {
                executor.submit(self.summarize_email, email): idx
                for idx, email in enumerate(emails)
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_index):
                idx = future_to_index[future]
                try:
                    summary = future.result()
                    summaries[idx] = summary
                except Exception as e:
                    logger.error(
                        f"Error processing email at index {idx}: {str(e)}. "
                        f"Using fallback summary"
                    )
                    summaries[idx] = self._get_fallback_summary(emails[idx])
        
        logger.info(f"Completed summarization of {len(emails)} emails")
        return summaries
