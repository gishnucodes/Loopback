"""Email ingestion module."""

from .gmail_client import (
    Email,
    GmailClient,
    GmailClientConfig,
    AuthenticationError,
)

# Legacy IMAP client (deprecated, use GmailClient instead)
from .email_client import (
    EmailClient,
    EmailClientConfig,
)

__all__ = [
    # Gmail API (recommended)
    'Email',
    'GmailClient',
    'GmailClientConfig',
    'AuthenticationError',
    # Legacy IMAP
    'EmailClient',
    'EmailClientConfig',
]
