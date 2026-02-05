#!/usr/bin/env python3
"""Test script to verify Gmail OAuth connection and email fetching."""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

import yaml
from src.ingestion import GmailClient, GmailClientConfig

def main():
    # Load config
    config_path = Path(__file__).parent / "config" / "settings.yaml"
    with open(config_path) as f:
        config_dict = yaml.safe_load(f)
    
    config = GmailClientConfig.from_dict(config_dict)
    
    print("🔐 Gmail OAuth Authentication")
    print("-" * 50)
    print("A browser window will open for you to sign in with Google.")
    print()
    
    try:
        with GmailClient(config) as client:
            print("✅ Authentication successful!")
            print()
            
            emails = client.fetch_recent_emails(hours=24)
            print(f"📬 Found {len(emails)} emails from the last 24 hours")
            print()
            
            # Show first 5 emails
            for i, email in enumerate(emails[:5], 1):
                print(f"--- Email {i} ---")
                print(f"From:    {email.sender}")
                print(f"Subject: {email.subject}")
                print(f"Date:    {email.date}")
                body_preview = email.body[:200] + "..." if len(email.body) > 200 else email.body
                print(f"Body:    {body_preview}")
                print()
            
            if len(emails) > 5:
                print(f"... and {len(emails) - 5} more emails")
                
    except FileNotFoundError as e:
        print(f"❌ Setup required:\n{e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
