"""Email client for IMAP-based email fetching."""

from __future__ import annotations

import imaplib
import email
import email.message
import logging
import os
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from email.header import decode_header
from email.utils import parsedate_to_datetime
from typing import List, Optional

from src.utils.text_cleaner import html_to_text, clean_email_body

logger = logging.getLogger(__name__)


@dataclass
class Email:
    """Represents a parsed email."""
    subject: str
    sender: str
    date: datetime
    body: str
    message_id: str = ""
    
    def __str__(self) -> str:
        return f"Email(from={self.sender}, subject={self.subject[:50]}...)"


@dataclass
class EmailClientConfig:
    """Configuration for the email client."""
    imap_server: str = "imap.gmail.com"
    imap_port: int = 993
    username: str = ""
    password: str = ""
    lookback_hours: int = 24
    max_emails: int = 100
    
    @classmethod
    def from_dict(cls, config: dict) -> "EmailClientConfig":
        """Create config from dictionary (e.g., loaded from YAML)."""
        email_config = config.get('email', {})
        
        # Resolve environment variables
        username = email_config.get('username', '')
        password = email_config.get('password', '')
        
        if username.startswith('${') and username.endswith('}'):
            env_var = username[2:-1]
            username = os.environ.get(env_var, '')
        
        if password.startswith('${') and password.endswith('}'):
            env_var = password[2:-1]
            password = os.environ.get(env_var, '')
        
        return cls(
            imap_server=email_config.get('imap_server', 'imap.gmail.com'),
            imap_port=email_config.get('imap_port', 993),
            username=username,
            password=password,
            lookback_hours=email_config.get('lookback_hours', 24),
            max_emails=email_config.get('max_emails', 100),
        )


class EmailClient:
    """IMAP email client for fetching and parsing emails."""
    
    def __init__(self, config: EmailClientConfig):
        """Initialize the email client.
        
        Args:
            config: EmailClientConfig with IMAP settings and credentials
        """
        self.config = config
        self._connection: Optional[imaplib.IMAP4_SSL] = None
    
    def connect(self) -> None:
        """Establish IMAP SSL connection and login.
        
        Raises:
            ConnectionError: If connection fails
            AuthenticationError: If login fails
        """
        try:
            logger.info(f"Connecting to {self.config.imap_server}:{self.config.imap_port}")
            self._connection = imaplib.IMAP4_SSL(
                self.config.imap_server, 
                self.config.imap_port
            )
            
            logger.info(f"Logging in as {self.config.username}")
            self._connection.login(self.config.username, self.config.password)
            logger.info("Successfully connected and authenticated")
            
        except imaplib.IMAP4.error as e:
            logger.error(f"IMAP authentication failed: {e}")
            raise AuthenticationError(f"Failed to authenticate: {e}") from e
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            raise ConnectionError(f"Failed to connect to IMAP server: {e}") from e
    
    def disconnect(self) -> None:
        """Close the IMAP connection gracefully."""
        if self._connection:
            try:
                self._connection.logout()
                logger.info("Disconnected from IMAP server")
            except Exception as e:
                logger.warning(f"Error during disconnect: {e}")
            finally:
                self._connection = None
    
    def __enter__(self) -> "EmailClient":
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.disconnect()
    
    def fetch_recent_emails(self, hours: Optional[int] = None) -> List[Email]:
        """Fetch emails from the last N hours.
        
        Args:
            hours: Number of hours to look back (defaults to config value)
            
        Returns:
            List of parsed Email objects
        """
        if not self._connection:
            raise ConnectionError("Not connected. Call connect() first.")
        
        hours = hours or self.config.lookback_hours
        since_date = datetime.now() - timedelta(hours=hours)
        
        # Select inbox
        self._connection.select('INBOX')
        
        # Search for emails since the date
        date_str = since_date.strftime('%d-%b-%Y')
        logger.info(f"Searching for emails since {date_str}")
        
        _, message_ids = self._connection.search(None, f'SINCE {date_str}')
        
        if not message_ids[0]:
            logger.info("No emails found in the specified period")
            return []
        
        email_ids = message_ids[0].split()
        logger.info(f"Found {len(email_ids)} emails")
        
        # Limit the number of emails
        if len(email_ids) > self.config.max_emails:
            email_ids = email_ids[-self.config.max_emails:]
            logger.info(f"Limited to {self.config.max_emails} most recent emails")
        
        emails = []
        for email_id in email_ids:
            try:
                parsed = self._fetch_and_parse(email_id)
                if parsed:
                    emails.append(parsed)
            except Exception as e:
                logger.warning(f"Failed to parse email {email_id}: {e}")
                continue
        
        logger.info(f"Successfully parsed {len(emails)} emails")
        return emails
    
    def _fetch_and_parse(self, email_id: bytes) -> Optional[Email]:
        """Fetch and parse a single email by ID.
        
        Args:
            email_id: IMAP message ID
            
        Returns:
            Parsed Email object or None if parsing fails
        """
        _, msg_data = self._connection.fetch(email_id, '(RFC822)')
        
        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                return self._parse_email(msg)
        
        return None
    
    def _parse_email(self, msg: email.message.Message) -> Email:
        """Parse an email message into our Email dataclass.
        
        Args:
            msg: Python email.message.Message object
            
        Returns:
            Parsed Email object
        """
        # Decode subject
        subject = self._decode_header_value(msg.get('Subject', ''))
        
        # Get sender
        sender = self._decode_header_value(msg.get('From', ''))
        
        # Parse date
        date_str = msg.get('Date', '')
        try:
            date = parsedate_to_datetime(date_str)
        except Exception:
            date = datetime.now()
        
        # Get message ID
        message_id = msg.get('Message-ID', '')
        
        # Extract body
        body = self._extract_body(msg)
        
        return Email(
            subject=subject,
            sender=sender,
            date=date,
            body=body,
            message_id=message_id,
        )
    
    def _decode_header_value(self, value: str) -> str:
        """Decode an email header value (handles encoded words).
        
        Args:
            value: Raw header value
            
        Returns:
            Decoded string
        """
        if not value:
            return ""
        
        decoded_parts = []
        for part, encoding in decode_header(value):
            if isinstance(part, bytes):
                try:
                    decoded_parts.append(part.decode(encoding or 'utf-8', errors='replace'))
                except (LookupError, UnicodeDecodeError):
                    decoded_parts.append(part.decode('utf-8', errors='replace'))
            else:
                decoded_parts.append(part)
        
        return ''.join(decoded_parts)
    
    def _extract_body(self, msg: email.message.Message) -> str:
        """Extract the text body from an email message.
        
        Prefers text/plain, falls back to text/html with conversion.
        
        Args:
            msg: Email message object
            
        Returns:
            Cleaned text content of the email body
        """
        text_body = None
        html_body = None
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get('Content-Disposition', ''))
                
                # Skip attachments
                if 'attachment' in content_disposition:
                    continue
                
                if content_type == 'text/plain' and text_body is None:
                    text_body = self._decode_payload(part)
                elif content_type == 'text/html' and html_body is None:
                    html_body = self._decode_payload(part)
        else:
            content_type = msg.get_content_type()
            if content_type == 'text/plain':
                text_body = self._decode_payload(msg)
            elif content_type == 'text/html':
                html_body = self._decode_payload(msg)
        
        # Prefer plain text, fall back to HTML
        if text_body:
            return clean_email_body(text_body)
        elif html_body:
            text = html_to_text(html_body)
            return clean_email_body(text)
        
        return ""
    
    def _decode_payload(self, part: email.message.Message) -> str:
        """Decode the payload of an email part.
        
        Args:
            part: Email message part
            
        Returns:
            Decoded string content
        """
        payload = part.get_payload(decode=True)
        
        if payload is None:
            return ""
        
        # Try to determine charset
        charset = part.get_content_charset() or 'utf-8'
        
        try:
            return payload.decode(charset, errors='replace')
        except (LookupError, UnicodeDecodeError):
            # Fallback to UTF-8
            return payload.decode('utf-8', errors='replace')


class AuthenticationError(Exception):
    """Raised when IMAP authentication fails."""
    pass
