"""Gmail API client with OAuth2 authentication."""

from __future__ import annotations

import base64
import logging
import os
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from src.utils.text_cleaner import html_to_text, clean_email_body

logger = logging.getLogger(__name__)

# Gmail API scopes - read-only access to emails
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


@dataclass
class Email:
    """Represents a parsed email."""
    subject: str
    sender: str
    date: datetime
    body: str
    message_id: str = ""
    
    def __str__(self) -> str:
        truncated = self.subject[:50] + "..." if len(self.subject) > 50 else self.subject
        return f"Email(from={self.sender}, subject={truncated})"


@dataclass
class GmailClientConfig:
    """Configuration for the Gmail client."""
    credentials_path: str = "config/credentials.json"
    token_path: str = "config/token.json"
    lookback_hours: int = 24
    max_emails: int = 100
    
    @classmethod
    def from_dict(cls, config: dict) -> "GmailClientConfig":
        """Create config from dictionary (e.g., loaded from YAML)."""
        email_config = config.get('email', {})
        
        return cls(
            credentials_path=email_config.get('credentials_path', 'config/credentials.json'),
            token_path=email_config.get('token_path', 'config/token.json'),
            lookback_hours=email_config.get('lookback_hours', 24),
            max_emails=email_config.get('max_emails', 100),
        )


class GmailClient:
    """Gmail API client with OAuth2 authentication.
    
    Usage:
        config = GmailClientConfig()
        with GmailClient(config) as client:
            emails = client.fetch_recent_emails(hours=24)
    """
    
    def __init__(self, config: GmailClientConfig):
        """Initialize the Gmail client.
        
        Args:
            config: GmailClientConfig with OAuth settings
        """
        self.config = config
        self._service = None
        self._credentials: Optional[Credentials] = None
    
    def authenticate(self) -> None:
        """Authenticate with Google OAuth2.
        
        Opens a browser window for user to sign in with Google.
        Stores tokens for future use.
        
        Raises:
            FileNotFoundError: If credentials.json is missing
            Exception: If authentication fails
        """
        creds = None
        token_path = Path(self.config.token_path)
        credentials_path = Path(self.config.credentials_path)
        
        # Check if we have a saved token
        if token_path.exists():
            logger.info("Loading saved credentials...")
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        
        # If no valid credentials, run OAuth flow
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Refreshing expired credentials...")
                creds.refresh(Request())
            else:
                if not credentials_path.exists():
                    raise FileNotFoundError(
                        f"OAuth credentials not found at {credentials_path}\n"
                        "Please download credentials.json from Google Cloud Console:\n"
                        "1. Go to https://console.cloud.google.com/\n"
                        "2. APIs & Services → Credentials\n"
                        "3. Create OAuth client ID (Desktop app)\n"
                        "4. Download and save as config/credentials.json"
                    )
                
                logger.info("Starting OAuth flow - browser will open...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(credentials_path), SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            token_path.parent.mkdir(parents=True, exist_ok=True)
            with open(token_path, 'w') as token:
                token.write(creds.to_json())
            logger.info(f"Credentials saved to {token_path}")
        
        self._credentials = creds
        self._service = build('gmail', 'v1', credentials=creds)
        logger.info("Successfully authenticated with Gmail API")
    
    def disconnect(self) -> None:
        """Clean up the Gmail service."""
        self._service = None
        self._credentials = None
    
    def __enter__(self) -> "GmailClient":
        """Context manager entry."""
        self.authenticate()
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
        if not self._service:
            raise ConnectionError("Not authenticated. Call authenticate() first.")
        
        hours = hours or self.config.lookback_hours
        since_date = datetime.now() - timedelta(hours=hours)
        
        # Gmail query format: after:YYYY/MM/DD
        query = f"after:{since_date.strftime('%Y/%m/%d')}"
        logger.info(f"Searching for emails with query: {query}")
        
        try:
            # List messages matching the query
            results = self._service.users().messages().list(
                userId='me',
                q=query,
                maxResults=self.config.max_emails
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                logger.info("No emails found in the specified period")
                return []
            
            logger.info(f"Found {len(messages)} emails")
            
            emails = []
            for msg in messages:
                try:
                    parsed = self._fetch_and_parse(msg['id'])
                    if parsed:
                        emails.append(parsed)
                except Exception as e:
                    logger.warning(f"Failed to parse email {msg['id']}: {e}")
                    continue
            
            logger.info(f"Successfully parsed {len(emails)} emails")
            return emails
            
        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise
    
    def _fetch_and_parse(self, message_id: str) -> Optional[Email]:
        """Fetch and parse a single email by ID.
        
        Args:
            message_id: Gmail message ID
            
        Returns:
            Parsed Email object or None if parsing fails
        """
        msg = self._service.users().messages().get(
            userId='me',
            id=message_id,
            format='full'
        ).execute()
        
        return self._parse_message(msg)
    
    def _parse_message(self, msg: dict) -> Email:
        """Parse a Gmail API message into our Email dataclass.
        
        Args:
            msg: Gmail API message dict
            
        Returns:
            Parsed Email object
        """
        headers = {h['name'].lower(): h['value'] for h in msg['payload'].get('headers', [])}
        
        subject = headers.get('subject', '(No Subject)')
        sender = headers.get('from', '')
        message_id = headers.get('message-id', msg['id'])
        
        # Parse date
        date_str = headers.get('date', '')
        try:
            from email.utils import parsedate_to_datetime
            date = parsedate_to_datetime(date_str)
        except Exception:
            # Gmail provides internalDate as epoch ms
            internal_date = int(msg.get('internalDate', 0)) / 1000
            date = datetime.fromtimestamp(internal_date)
        
        # Extract body
        body = self._extract_body(msg['payload'])
        
        return Email(
            subject=subject,
            sender=sender,
            date=date,
            body=body,
            message_id=message_id,
        )
    
    def _extract_body(self, payload: dict) -> str:
        """Extract the text body from a Gmail message payload.
        
        Args:
            payload: Gmail message payload dict
            
        Returns:
            Cleaned text content
        """
        text_body = None
        html_body = None
        
        def process_part(part: dict) -> None:
            nonlocal text_body, html_body
            
            mime_type = part.get('mimeType', '')
            
            if mime_type == 'text/plain' and text_body is None:
                data = part.get('body', {}).get('data', '')
                if data:
                    text_body = base64.urlsafe_b64decode(data).decode('utf-8', errors='replace')
            
            elif mime_type == 'text/html' and html_body is None:
                data = part.get('body', {}).get('data', '')
                if data:
                    html_body = base64.urlsafe_b64decode(data).decode('utf-8', errors='replace')
            
            # Recursively process nested parts
            for sub_part in part.get('parts', []):
                process_part(sub_part)
        
        # Process the payload
        process_part(payload)
        
        # Also check top-level body
        if payload.get('body', {}).get('data'):
            mime_type = payload.get('mimeType', '')
            data = payload['body']['data']
            decoded = base64.urlsafe_b64decode(data).decode('utf-8', errors='replace')
            
            if mime_type == 'text/plain' and text_body is None:
                text_body = decoded
            elif mime_type == 'text/html' and html_body is None:
                html_body = decoded
        
        # Prefer plain text, fall back to HTML
        if text_body:
            return clean_email_body(text_body)
        elif html_body:
            text = html_to_text(html_body)
            return clean_email_body(text)
        
        return ""


class AuthenticationError(Exception):
    """Raised when OAuth authentication fails."""
    pass
