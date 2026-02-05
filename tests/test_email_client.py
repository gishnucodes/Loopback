"""Tests for email client."""

import os
import pytest
from datetime import datetime

# Add src to path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.ingestion import Email, EmailClient, EmailClientConfig, AuthenticationError
from src.utils import html_to_text, clean_email_body, normalize_company_name


class TestTextCleaner:
    """Tests for text cleaning utilities."""
    
    def test_html_to_text_basic(self):
        html = "<p>Hello <strong>World</strong></p>"
        result = html_to_text(html)
        assert "Hello" in result
        assert "World" in result
    
    def test_html_to_text_script_removal(self):
        html = "<p>Text</p><script>alert('bad')</script>"
        result = html_to_text(html)
        assert "alert" not in result
        assert "Text" in result
    
    def test_clean_email_body_removes_quotes(self):
        text = "Hello\n\n> This is quoted\n> Another quote"
        result = clean_email_body(text)
        assert ">" not in result
    
    def test_clean_email_body_removes_signature(self):
        text = "Main content\n\n--\nJohn Doe\nCompany Inc"
        result = clean_email_body(text)
        assert "John Doe" not in result
        assert "Main content" in result
    
    def test_normalize_company_name(self):
        assert normalize_company_name("Google, Inc.") == "google"
        assert normalize_company_name("Apple Inc") == "apple"
        assert normalize_company_name("Microsoft Corporation") == "microsoft"
        assert normalize_company_name("Meta Platforms, LLC") == "meta platforms"


class TestEmailClientConfig:
    """Tests for email client configuration."""
    
    def test_from_dict_basic(self):
        config_dict = {
            'email': {
                'imap_server': 'imap.test.com',
                'imap_port': 993,
                'username': 'test@test.com',
                'password': 'secret',
            }
        }
        config = EmailClientConfig.from_dict(config_dict)
        assert config.imap_server == 'imap.test.com'
        assert config.username == 'test@test.com'
    
    def test_from_dict_with_env_vars(self):
        os.environ['TEST_EMAIL_USER'] = 'env_user@test.com'
        os.environ['TEST_EMAIL_PASS'] = 'env_pass'
        
        config_dict = {
            'email': {
                'username': '${TEST_EMAIL_USER}',
                'password': '${TEST_EMAIL_PASS}',
            }
        }
        config = EmailClientConfig.from_dict(config_dict)
        assert config.username == 'env_user@test.com'
        assert config.password == 'env_pass'
        
        # Cleanup
        del os.environ['TEST_EMAIL_USER']
        del os.environ['TEST_EMAIL_PASS']


class TestEmailDataclass:
    """Tests for Email dataclass."""
    
    def test_email_creation(self):
        email = Email(
            subject="Test Subject",
            sender="sender@test.com",
            date=datetime.now(),
            body="Email body content",
        )
        assert email.subject == "Test Subject"
        assert "test.com" in email.sender
    
    def test_email_str(self):
        email = Email(
            subject="A very long subject line that should be truncated",
            sender="sender@test.com",
            date=datetime.now(),
            body="Body",
        )
        result = str(email)
        assert "sender@test.com" in result


# Integration tests - require real credentials
@pytest.mark.skipif(
    not os.environ.get('EMAIL_USER') or not os.environ.get('EMAIL_PASSWORD'),
    reason="Email credentials not set"
)
class TestEmailClientIntegration:
    """Integration tests for email client (requires real credentials)."""
    
    def test_connect_and_fetch(self):
        config = EmailClientConfig(
            username=os.environ['EMAIL_USER'],
            password=os.environ['EMAIL_PASSWORD'],
        )
        
        with EmailClient(config) as client:
            emails = client.fetch_recent_emails(hours=24)
            # Just verify we can connect and fetch without error
            assert isinstance(emails, list)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
