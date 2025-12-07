"""
Configuration models and loading for Inbox Whisperer backend.

This module defines Pydantic models for configuration and provides
functionality to load and validate configuration from YAML files.
"""

import os
import sys
from pathlib import Path
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator
import yaml


class IMAPConfig(BaseModel):
    """IMAP server configuration."""
    
    server: str = Field(..., description="IMAP server hostname")
    port: int = Field(..., ge=1, le=65535, description="IMAP server port")
    email: EmailStr = Field(..., description="Email address for authentication")
    password: str = Field(..., description="Email account password")
    use_ssl: bool = Field(default=True, description="Use SSL/TLS connection")
    
    @field_validator('server')
    @classmethod
    def validate_server_not_empty(cls, v: str) -> str:
        """Ensure server hostname is not empty."""
        if not v or not v.strip():
            raise ValueError("IMAP server hostname cannot be empty")
        return v.strip()
    
    @field_validator('password')
    @classmethod
    def validate_password_not_empty(cls, v: str) -> str:
        """Ensure password is not empty."""
        if not v:
            raise ValueError("IMAP password cannot be empty")
        return v


class LLMConfig(BaseModel):
    """LLM API configuration."""
    
    api_key: str = Field(..., description="LLM API key or 'ollama' for local Ollama")
    model: str = Field(default="gpt-4", description="LLM model name")
    base_url: Optional[str] = Field(default=None, description="Custom base URL (for Ollama: http://localhost:11434/v1)")
    temperature: float = Field(
        default=0.3, 
        ge=0.0, 
        le=2.0, 
        description="Sampling temperature"
    )
    max_tokens: int = Field(
        default=150, 
        ge=1, 
        description="Maximum tokens in response"
    )
    
    @field_validator('api_key')
    @classmethod
    def validate_api_key_not_empty(cls, v: str) -> str:
        """Ensure API key is not empty."""
        if not v or not v.strip():
            raise ValueError("LLM API key cannot be empty")
        return v.strip()
    
    @field_validator('model')
    @classmethod
    def validate_model_not_empty(cls, v: str) -> str:
        """Ensure model name is not empty."""
        if not v or not v.strip():
            raise ValueError("LLM model name cannot be empty")
        return v.strip()


class TelegramConfig(BaseModel):
    """Telegram notification configuration."""
    
    enabled: bool = Field(default=False, description="Enable Telegram notifications")
    bot_token: Optional[str] = Field(default=None, description="Telegram bot token")
    chat_id: Optional[str] = Field(default=None, description="Telegram chat ID")
    
    def model_post_init(self, __context) -> None:
        """Validate that if enabled, credentials are provided."""
        if self.enabled:
            if not self.bot_token or not self.bot_token.strip():
                raise ValueError(
                    "Telegram bot_token is required when notifications are enabled"
                )
            if not self.chat_id or not self.chat_id.strip():
                raise ValueError(
                    "Telegram chat_id is required when notifications are enabled"
                )


class AutoArchiveConfig(BaseModel):
    """Auto-archive configuration."""
    
    enabled: bool = Field(default=False, description="Enable auto-archive")
    categories: List[str] = Field(
        default=["Low Priority", "Newsletters"],
        description="Categories to auto-archive"
    )
    
    @field_validator('categories')
    @classmethod
    def validate_categories_not_empty_if_enabled(cls, v: List[str]) -> List[str]:
        """Ensure categories list is not empty."""
        # Note: We can't check 'enabled' here in field validator
        # Will validate in model_post_init
        return v
    
    def model_post_init(self, __context) -> None:
        """Validate that if enabled, categories are provided."""
        if self.enabled and not self.categories:
            raise ValueError(
                "At least one category must be specified when auto-archive is enabled"
            )


class OutputConfig(BaseModel):
    """Output directory configuration."""
    
    directory: str = Field(default="digest", description="Output directory path")
    
    @field_validator('directory')
    @classmethod
    def validate_directory_not_empty(cls, v: str) -> str:
        """Ensure directory path is not empty."""
        if not v or not v.strip():
            raise ValueError("Output directory cannot be empty")
        return v.strip()


class AppConfig(BaseModel):
    """Complete application configuration."""
    
    imap: IMAPConfig = Field(..., description="IMAP configuration")
    llm: LLMConfig = Field(..., description="LLM configuration")
    telegram: TelegramConfig = Field(
        default_factory=TelegramConfig,
        description="Telegram configuration"
    )
    auto_archive: AutoArchiveConfig = Field(
        default_factory=AutoArchiveConfig,
        description="Auto-archive configuration"
    )
    output: OutputConfig = Field(
        default_factory=OutputConfig,
        description="Output configuration"
    )


def load_config(config_path: str) -> AppConfig:
    """
    Load and validate configuration from YAML file.
    
    Args:
        config_path: Path to the configuration YAML file
        
    Returns:
        AppConfig: Validated configuration object
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config file is invalid or missing required fields
        yaml.YAMLError: If YAML parsing fails
    """
    config_file = Path(config_path)
    
    # Check if file exists
    if not config_file.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}\n"
            f"Please create a config file at this location or specify a different path."
        )
    
    # Check if file is readable
    if not config_file.is_file():
        raise ValueError(
            f"Configuration path is not a file: {config_path}"
        )
    
    # Read and parse YAML
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ValueError(
            f"Failed to parse YAML configuration file: {config_path}\n"
            f"Error: {str(e)}"
        )
    except Exception as e:
        raise ValueError(
            f"Failed to read configuration file: {config_path}\n"
            f"Error: {str(e)}"
        )
    
    # Check if config is empty
    if config_data is None:
        raise ValueError(
            f"Configuration file is empty: {config_path}"
        )
    
    # Validate and create AppConfig
    try:
        config = AppConfig(**config_data)
    except Exception as e:
        raise ValueError(
            f"Invalid configuration in {config_path}\n"
            f"Error: {str(e)}\n\n"
            f"Please ensure all required fields are present:\n"
            f"  - imap: server, port, email, password\n"
            f"  - llm: api_key\n"
            f"Optional fields:\n"
            f"  - telegram: enabled, bot_token, chat_id\n"
            f"  - auto_archive: enabled, categories\n"
            f"  - output: directory"
        )
    
    return config
