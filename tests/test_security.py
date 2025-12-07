"""
Unit tests for security module.
"""

import pytest
from pathlib import Path
from src.backend.security import (
    SecurityError,
    StorageSecurityValidator,
    HTTPSValidator,
    DataTransmissionAuditor
)


class TestStorageSecurityValidator:
    """Test the StorageSecurityValidator class."""
    
    def test_validate_local_path_valid(self):
        """Test validation of valid local paths."""
        # Test relative path
        path = StorageSecurityValidator.validate_local_path("digest")
        assert isinstance(path, Path)
        assert path.is_absolute()
        
        # Test absolute path
        abs_path = Path.cwd() / "test"
        path = StorageSecurityValidator.validate_local_path(str(abs_path))
        assert isinstance(path, Path)
        assert path.is_absolute()
    
    def test_validate_local_path_rejects_http(self):
        """Test rejection of HTTP URLs."""
        with pytest.raises(SecurityError, match="Remote storage path detected"):
            StorageSecurityValidator.validate_local_path("http://example.com/file.txt")
    
    def test_validate_local_path_rejects_https(self):
        """Test rejection of HTTPS URLs."""
        with pytest.raises(SecurityError, match="Remote storage path detected"):
            StorageSecurityValidator.validate_local_path("https://example.com/file.txt")
    
    def test_validate_local_path_rejects_ftp(self):
        """Test rejection of FTP URLs."""
        with pytest.raises(SecurityError, match="Remote storage path detected"):
            StorageSecurityValidator.validate_local_path("ftp://example.com/file.txt")
    
    def test_validate_local_path_rejects_unc_backslash(self):
        """Test rejection of UNC paths with backslashes."""
        with pytest.raises(SecurityError, match="Network path detected"):
            StorageSecurityValidator.validate_local_path(r"\\server\share\file.txt")
    
    def test_validate_local_path_rejects_unc_forward_slash(self):
        """Test rejection of UNC paths with forward slashes."""
        with pytest.raises(SecurityError, match="Network path detected"):
            StorageSecurityValidator.validate_local_path("//server/share/file.txt")
    
    def test_validate_write_operation(self):
        """Test write operation validation."""
        path = StorageSecurityValidator.validate_write_operation("test.txt", "test write")
        assert isinstance(path, Path)
        assert path.is_absolute()


class TestHTTPSValidator:
    """Test the HTTPSValidator class."""
    
    def test_validate_https_url_valid(self):
        """Test validation of valid HTTPS URLs."""
        url = HTTPSValidator.validate_https_url("https://api.openai.com/v1", "OpenAI")
        assert url == "https://api.openai.com/v1"
    
    def test_validate_https_url_rejects_http(self):
        """Test rejection of HTTP URLs."""
        with pytest.raises(SecurityError, match="must use HTTPS encryption"):
            HTTPSValidator.validate_https_url("http://api.example.com", "API")
    
    def test_validate_https_url_rejects_no_scheme(self):
        """Test rejection of URLs without scheme."""
        with pytest.raises(SecurityError, match="missing protocol scheme"):
            HTTPSValidator.validate_https_url("api.example.com", "API")
    
    def test_get_openai_base_url(self):
        """Test getting OpenAI base URL."""
        url = HTTPSValidator.get_openai_base_url()
        assert url == "https://api.openai.com/v1"
        assert url.startswith("https://")


class TestDataTransmissionAuditor:
    """Test the DataTransmissionAuditor class."""
    
    def test_validate_destination_openai_valid(self):
        """Test validation of valid OpenAI destination."""
        auditor = DataTransmissionAuditor()
        result = auditor.validate_destination("https://api.openai.com/v1/chat", "openai")
        assert result is True
    
    def test_validate_destination_telegram_valid(self):
        """Test validation of valid Telegram destination."""
        auditor = DataTransmissionAuditor()
        result = auditor.validate_destination("https://api.telegram.org/bot123", "telegram")
        assert result is True
    
    def test_validate_destination_unauthorized_service(self):
        """Test rejection of unauthorized service type."""
        auditor = DataTransmissionAuditor()
        with pytest.raises(SecurityError, match="Unauthorized service type"):
            auditor.validate_destination("https://api.example.com", "unknown")
    
    def test_validate_destination_unauthorized_host(self):
        """Test rejection of unauthorized hostname."""
        auditor = DataTransmissionAuditor()
        with pytest.raises(SecurityError, match="Unauthorized destination"):
            auditor.validate_destination("https://evil.com", "openai")
    
    def test_log_transmission_success(self):
        """Test logging successful transmission."""
        auditor = DataTransmissionAuditor()
        # Should not raise any exceptions
        auditor.log_transmission("openai", "api.openai.com", "test_data", success=True)
    
    def test_log_transmission_failure(self):
        """Test logging failed transmission."""
        auditor = DataTransmissionAuditor()
        # Should not raise any exceptions
        auditor.log_transmission("openai", "api.openai.com", "test_data", success=False)
