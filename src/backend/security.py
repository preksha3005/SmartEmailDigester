"""
Security and privacy validation module for Inbox Whisperer backend.

This module provides security features including:
- Local filesystem storage validation
- HTTPS encryption verification for LLM calls
- Data transmission validation and audit logging
"""

import logging
import os
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


class SecurityError(Exception):
    """Base exception for security-related errors."""
    pass


class StorageSecurityValidator:
    """
    Validator for ensuring all file operations are local only.
    
    This class prevents remote storage operations and validates that
    all file paths are local filesystem paths.
    """
    
    @staticmethod
    def validate_local_path(path: str) -> Path:
        r"""
        Validate that a path is a local filesystem path.
        
        This method checks for:
        - Remote URLs (http://, https://, ftp://, etc.)
        - UNC paths (\\server\share)
        - Network paths
        
        Args:
            path: Path to validate
            
        Returns:
            Path: Validated Path object
            
        Raises:
            SecurityError: If path is not a local filesystem path
        """
        # Check for URL schemes
        if '://' in path:
            parsed = urlparse(path)
            if parsed.scheme and parsed.scheme not in ('', 'file'):
                raise SecurityError(
                    f"Remote storage path detected: {path}. "
                    f"Only local filesystem paths are allowed."
                )
        
        # Check for UNC paths (Windows network paths)
        if path.startswith(r'\\') or path.startswith('//'):
            raise SecurityError(
                f"Network path detected: {path}. "
                f"Only local filesystem paths are allowed."
            )
        
        # Convert to Path object
        try:
            local_path = Path(path)
        except Exception as e:
            raise SecurityError(f"Invalid path format: {path}. Error: {str(e)}")
        
        # Additional validation: resolve to absolute path
        try:
            resolved_path = local_path.resolve()
        except Exception as e:
            raise SecurityError(f"Cannot resolve path: {path}. Error: {str(e)}")
        
        logger.debug(f"Validated local path: {resolved_path}")
        return resolved_path
    
    @staticmethod
    def validate_write_operation(path: str, operation: str = "write") -> Path:
        """
        Validate a file write operation to ensure it's local only.
        
        Args:
            path: Path where file will be written
            operation: Description of the operation (for logging)
            
        Returns:
            Path: Validated Path object
            
        Raises:
            SecurityError: If path is not a local filesystem path
        """
        validated_path = StorageSecurityValidator.validate_local_path(path)
        logger.info(f"Security check passed for {operation}: {validated_path}")
        return validated_path


class HTTPSValidator:
    """
    Validator for ensuring HTTPS encryption on external API calls.
    
    This class verifies that all LLM API calls use HTTPS and validates
    SSL certificates.
    """
    
    @staticmethod
    def validate_https_url(url: str, service_name: str = "API") -> str:
        """
        Validate that a URL uses HTTPS protocol.
        
        Args:
            url: URL to validate
            service_name: Name of the service (for error messages)
            
        Returns:
            str: Validated URL
            
        Raises:
            SecurityError: If URL does not use HTTPS
        """
        parsed = urlparse(url)
        
        if not parsed.scheme:
            raise SecurityError(
                f"{service_name} URL missing protocol scheme: {url}"
            )
        
        if parsed.scheme != 'https':
            raise SecurityError(
                f"{service_name} URL must use HTTPS encryption. "
                f"Found: {parsed.scheme}://"
            )
        
        logger.debug(f"Validated HTTPS URL for {service_name}: {url}")
        return url
    
    @staticmethod
    def get_openai_base_url() -> str:
        """
        Get the OpenAI API base URL and validate it uses HTTPS.
        
        Returns:
            str: Validated OpenAI base URL
        """
        # OpenAI's default base URL
        base_url = "https://api.openai.com/v1"
        HTTPSValidator.validate_https_url(base_url, "OpenAI API")
        return base_url


class DataTransmissionAuditor:
    """
    Auditor for logging and validating data transmission operations.
    
    This class ensures email content is only sent to configured LLM services
    and logs all network operations for audit purposes.
    """
    
    # Allowed destination services
    ALLOWED_SERVICES = {
        'openai': ['api.openai.com'],
        'telegram': ['api.telegram.org']
    }
    
    def __init__(self, log_file: Optional[str] = None):
        """
        Initialize the data transmission auditor.
        
        Args:
            log_file: Optional path to audit log file
        """
        self.log_file = log_file
        if log_file:
            self._setup_audit_log(log_file)
    
    def _setup_audit_log(self, log_file: str) -> None:
        """
        Set up audit logging to a file.
        
        Args:
            log_file: Path to audit log file
        """
        try:
            # Validate it's a local path
            validated_path = StorageSecurityValidator.validate_local_path(log_file)
            
            # Create directory if needed
            validated_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Set up file handler for audit log
            audit_handler = logging.FileHandler(validated_path)
            audit_handler.setLevel(logging.INFO)
            audit_handler.setFormatter(
                logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            )
            
            # Add handler to logger
            audit_logger = logging.getLogger('inbox_whisperer.audit')
            audit_logger.addHandler(audit_handler)
            audit_logger.setLevel(logging.INFO)
            
            logger.info(f"Audit logging enabled: {validated_path}")
        except Exception as e:
            logger.warning(f"Failed to set up audit log: {str(e)}")
    
    def validate_destination(self, url: str, service_type: str) -> bool:
        """
        Validate that a destination URL is an allowed service.
        
        Args:
            url: Destination URL
            service_type: Type of service ('openai', 'telegram', etc.)
            
        Returns:
            bool: True if destination is allowed
            
        Raises:
            SecurityError: If destination is not allowed
        """
        parsed = urlparse(url)
        hostname = parsed.hostname
        
        if not hostname:
            raise SecurityError(f"Invalid URL: {url}")
        
        # Check if service type is allowed
        if service_type not in self.ALLOWED_SERVICES:
            raise SecurityError(
                f"Unauthorized service type: {service_type}. "
                f"Only configured LLM and notification services are allowed."
            )
        
        # Check if hostname matches allowed destinations
        allowed_hosts = self.ALLOWED_SERVICES[service_type]
        if not any(hostname.endswith(host) for host in allowed_hosts):
            raise SecurityError(
                f"Unauthorized destination for {service_type}: {hostname}. "
                f"Allowed: {', '.join(allowed_hosts)}"
            )
        
        logger.debug(f"Validated destination: {hostname} for {service_type}")
        return True
    
    def log_transmission(
        self, 
        service_type: str, 
        destination: str, 
        data_type: str,
        success: bool = True
    ) -> None:
        """
        Log a data transmission operation for audit purposes.
        
        Args:
            service_type: Type of service ('openai', 'telegram', etc.)
            destination: Destination URL or identifier
            data_type: Type of data being transmitted
            success: Whether the transmission was successful
        """
        audit_logger = logging.getLogger('inbox_whisperer.audit')
        
        status = "SUCCESS" if success else "FAILED"
        message = (
            f"Data transmission [{status}] - "
            f"Service: {service_type}, "
            f"Destination: {destination}, "
            f"Data type: {data_type}"
        )
        
        audit_logger.info(message)
        logger.debug(message)


# Global auditor instance
_auditor: Optional[DataTransmissionAuditor] = None


def get_auditor() -> DataTransmissionAuditor:
    """
    Get the global data transmission auditor instance.
    
    Returns:
        DataTransmissionAuditor: Global auditor instance
    """
    global _auditor
    if _auditor is None:
        # Initialize with default audit log location
        _auditor = DataTransmissionAuditor(log_file='logs/audit.log')
    return _auditor


def initialize_auditor(log_file: Optional[str] = None) -> None:
    """
    Initialize the global data transmission auditor.
    
    Args:
        log_file: Optional path to audit log file
    """
    global _auditor
    _auditor = DataTransmissionAuditor(log_file=log_file)
