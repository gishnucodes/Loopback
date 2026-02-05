# LLM Module - Work Tracker

## Purpose
Interface with local SLMs via Ollama for email classification and data extraction.

## Phase: 2 (Week 2) - "The Brain"

---

## Pending Work

### `engine.py` - Ollama API Wrapper

#### Core Functionality
- [ ] Create `LLMEngine` class:
  - [ ] `__init__(self, model="phi-4", base_url="http://localhost:11434")`
  - [ ] `generate(prompt: str) -> str` - Raw text generation
  - [ ] `generate_json(prompt: str, schema: dict) -> dict` - Forced JSON output
  - [ ] `health_check() -> bool` - Verify Ollama is running

#### Configuration
- [ ] Support configurable temperature
- [ ] Support max_tokens limit
- [ ] Add timeout handling

#### Error Handling
- [ ] Handle Ollama not running
- [ ] Handle model not pulled
- [ ] Handle malformed JSON responses (retry logic)

---

### `router.py` - Email Classification

#### Router Logic
- [ ] Create `EmailRouter` class:
  - [ ] `classify(email_text: str) -> Literal["JOB", "FINANCE", "OTHER"]`
- [ ] Implement Router Prompt:
  ```
  System: You are an email classifier. Respond with one word: JOB, FINANCE, or OTHER.
  User: Subject: {subject}. Body: {body}
  ```
- [ ] Parse and validate single-word response

#### Extractors
- [ ] `extract_job(email_text: str) -> JobData`:
  ```python
  @dataclass
  class JobData:
      company: str
      status: Literal["APPLIED", "INTERVIEW", "REJECTED", "OFFER"]
      sentiment: Literal["POSITIVE", "NEGATIVE", "NEUTRAL"]
  ```
- [ ] `extract_finance(email_text: str) -> FinanceData`:
  ```python
  @dataclass
  class FinanceData:
      merchant: str
      amount: float
      currency: str
      category: str
  ```

---

## Testing Goals
- [ ] Input an email string, output a Python dictionary
- [ ] Test with real job rejection emails
- [ ] Test with bank transaction notifications

---

## Dependencies
- `ollama` Python package
- `pydantic` (optional, for response validation)
