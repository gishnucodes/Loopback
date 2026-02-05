# Utils Module - Work Tracker

## Purpose
Shared utility functions used across the application.

---

## Pending Work

### `text_cleaner.py`

#### Company Name Normalization
- [ ] Implement `normalize_company(name: str) -> str`:
  - [ ] Convert to lowercase
  - [ ] Remove common suffixes: "Inc", "Inc.", "Ltd", "Ltd.", "LLC", "Corp", "Corporation"
  - [ ] Remove punctuation
  - [ ] Strip whitespace
  - [ ] Example: "Google, Inc." → "google"

#### Email Text Sanitization
- [ ] Implement `sanitize_email_body(text: str) -> str`:
  - [ ] Remove email signatures
  - [ ] Remove quoted replies ("On ... wrote:")
  - [ ] Remove excessive whitespace
  - [ ] Truncate to max length (for LLM context limits)

#### HTML Handling
- [ ] Implement `html_to_text(html: str) -> str`:
  - [ ] Strip all HTML tags
  - [ ] Decode HTML entities
  - [ ] Preserve basic structure (newlines for <br>, <p>)

---

### Future Utilities (Low Priority)
- [ ] `date_parser.py` - Parse various date formats from emails
- [ ] `currency.py` - Currency detection and normalization

---

## Dependencies
- `html2text` or `beautifulsoup4` (optional)
- `re` (stdlib)
