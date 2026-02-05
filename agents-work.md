# Loopback - Project Overview

## Status: 🚧 In Development

**Loopback** is a privacy-first, local-first life tracker that parses email notifications to track job applications and personal finance using local SLMs (Phi-4/Gemma 2).

---

## Implementation Roadmap

| Phase | Module | Timeline | Status |
|-------|--------|----------|--------|
| 1 | The Crawler (Ingestion) | Week 1 | [ ] Not Started |
| 2 | The Brain (LLM) | Week 2 | [ ] Not Started |
| 3 | The Memory (Database) | Week 3 | [ ] Not Started |
| 4 | The Face (Dashboard) | Week 4 | [ ] Not Started |

---

## Pending Root-Level Work

### `main.py`
- [ ] Create entry point script
- [ ] Implement CLI argument parsing
- [ ] Wire up the pipeline: Ingest → Route → Extract → Store
- [ ] Add scheduling/polling loop for periodic email checks

### `requirements.txt`
- [ ] Add core dependencies:
  - `imaplib` (stdlib)
  - `sqlalchemy`
  - `ollama` (Python client)
  - `streamlit`
  - `pyyaml`
  - `python-dotenv`
  - `rapidfuzz` (for fuzzy matching)

### `.gitignore`
- [ ] Add patterns for:
  - `data/user_data.db`
  - `__pycache__/`
  - `.env`
  - `venv/`

---

## Architecture Reference

```mermaid
graph TD
    A[Email Source] -->|IMAP Fetch| B(Ingestion Module)
    B -->|Sanitized Text| C{Router LLM}
    C -->|Class: Finance| D[Finance Extractor LLM]
    C -->|Class: Job| E[Job Extractor LLM]
    C -->|Class: Spam| X[Discard]
    D -->|JSON| F[Finance DB]
    E -->|JSON| G{State Manager}
    G -->|New Company| H[INSERT]
    G -->|Existing Company| I[UPDATE]
    F & H & I --> J[(SQLite)]
    J --> K[Dashboard]
```
