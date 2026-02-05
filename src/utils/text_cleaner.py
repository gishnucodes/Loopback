"""Text cleaning utilities for email processing."""

import re
from typing import Optional

try:
    import html2text
    HAS_HTML2TEXT = True
except ImportError:
    HAS_HTML2TEXT = False


def html_to_text(html: str) -> str:
    """Convert HTML content to plain text.
    
    Args:
        html: HTML string to convert
        
    Returns:
        Plain text representation of the HTML
    """
    if HAS_HTML2TEXT:
        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = True
        h.ignore_emphasis = False
        h.body_width = 0  # Don't wrap lines
        return h.handle(html)
    
    # Fallback: basic HTML stripping
    # Remove script and style elements
    text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
    
    # Convert common block elements to newlines
    text = re.sub(r'<br\s*/?>', '\n', text, flags=re.IGNORECASE)
    text = re.sub(r'</(p|div|tr|li|h[1-6])>', '\n', text, flags=re.IGNORECASE)
    
    # Remove all remaining tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Decode common HTML entities
    text = text.replace('&nbsp;', ' ')
    text = text.replace('&amp;', '&')
    text = text.replace('&lt;', '<')
    text = text.replace('&gt;', '>')
    text = text.replace('&quot;', '"')
    text = text.replace('&#39;', "'")
    
    return text.strip()


def clean_email_body(text: str, max_length: Optional[int] = 4000) -> str:
    """Clean email body text for LLM processing.
    
    Removes:
    - Email signatures
    - Quoted replies
    - Excessive whitespace
    - Common email footers
    
    Args:
        text: Raw email body text
        max_length: Maximum length to truncate to (for LLM context limits)
        
    Returns:
        Cleaned text suitable for LLM processing
    """
    if not text:
        return ""
    
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        stripped = line.strip()
        
        # Skip quoted reply indicators
        if stripped.startswith('>'):
            continue
        
        # Stop at "On ... wrote:" patterns (quoted reply start)
        if re.match(r'^On .+ wrote:$', stripped):
            break
        
        # Stop at common signature delimiters
        if stripped in ('--', '---', '— ', '__'):
            break
        
        # Skip "Sent from" footers
        if stripped.lower().startswith('sent from'):
            continue
        
        # Skip unsubscribe lines
        if 'unsubscribe' in stripped.lower():
            continue
        
        cleaned_lines.append(line)
    
    # Join and normalize whitespace
    result = '\n'.join(cleaned_lines)
    result = re.sub(r'\n{3,}', '\n\n', result)  # Max 2 consecutive newlines
    result = re.sub(r' {2,}', ' ', result)       # Max 1 space
    result = result.strip()
    
    # Truncate if needed
    if max_length and len(result) > max_length:
        result = result[:max_length] + '...'
    
    return result


def normalize_company_name(name: str) -> str:
    """Normalize company name for matching.
    
    Converts to lowercase and removes common suffixes like Inc, Ltd, LLC.
    
    Args:
        name: Company name to normalize
        
    Returns:
        Normalized name for database matching
    """
    if not name:
        return ""
    
    # Lowercase
    normalized = name.lower().strip()
    
    # Remove common suffixes
    suffixes = [
        r',?\s*inc\.?$',
        r',?\s*incorporated$',
        r',?\s*ltd\.?$',
        r',?\s*limited$',
        r',?\s*llc\.?$',
        r',?\s*corp\.?$',
        r',?\s*corporation$',
        r',?\s*co\.?$',
        r',?\s*company$',
        r',?\s*plc\.?$',
        r',?\s*gmbh$',
    ]
    
    for suffix in suffixes:
        normalized = re.sub(suffix, '', normalized, flags=re.IGNORECASE)
    
    # Remove punctuation and extra spaces
    normalized = re.sub(r'[^\w\s]', '', normalized)
    normalized = re.sub(r'\s+', ' ', normalized)
    
    return normalized.strip()
