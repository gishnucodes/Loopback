# Config Module - Work Tracker

## Purpose
Store all configuration files for the application, including IMAP settings and LLM prompt templates.

---

## Pending Work

### `settings.yaml`
- [ ] Create YAML structure with sections:
  ```yaml
  email:
    imap_server: ""      # e.g., imap.gmail.com
    imap_port: 993
    username: ""         # Load from env var
    password: ""         # Load from env var (app password)
    poll_interval_minutes: 60
    lookback_hours: 24

  llm:
    model: "phi-4"
    base_url: "http://localhost:11434"
    temperature: 0.1
    max_tokens: 256

  database:
    path: "data/user_data.db"
  ```
- [ ] Add support for environment variable interpolation
- [ ] Document all configuration options

### `prompt_templates.yaml`
- [ ] Define Router prompt (classify: JOB, FINANCE, OTHER)
- [ ] Define Job Extractor prompt (extract: company, status, sentiment)
- [ ] Define Finance Extractor prompt (extract: merchant, amount, currency, category)
- [ ] Add few-shot examples for each prompt
- [ ] Ensure output format enforces strict JSON

---

## Dependencies
- `pyyaml` for YAML parsing
- `python-dotenv` for environment variables
