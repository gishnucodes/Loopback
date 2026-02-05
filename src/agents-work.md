# Source Module - Work Tracker

## Purpose
Core application logic organized into submodules.

---

## Submodule Overview

| Module | Purpose | Phase |
|--------|---------|-------|
| `ingestion/` | IMAP email fetching | Phase 1 |
| `llm/` | Ollama integration & routing | Phase 2 |
| `database/` | SQLAlchemy models & State Manager | Phase 3 |
| `utils/` | Helper utilities | Ongoing |

---

## Pending Work

### Package Setup
- [ ] Create `__init__.py` in `src/`
- [ ] Create `__init__.py` in each submodule
- [ ] Define public API exports

### Integration
- [ ] Create `pipeline.py` to orchestrate:
  1. Fetch emails from `ingestion`
  2. Route via `llm.router`
  3. Extract via `llm.engine`
  4. Store via `database.operations`
