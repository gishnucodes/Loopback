# Database Module - Work Tracker

## Purpose
Define SQLAlchemy models and implement the State Manager for upsert logic.

## Phase: 3 (Week 3) - "The Memory"

---

## Pending Work

### `models.py` - SQLAlchemy Models

#### Jobs Table
- [ ] Create `Job` model:
  ```python
  class Job(Base):
      __tablename__ = "jobs"
      
      id: int                    # Primary Key
      company_name: str          # Display name ("Google")
      company_normalized: str    # Lowercase, stripped ("google")
      role_title: str            # e.g., "Software Engineer II"
      current_status: str        # Enum: APPLIED, INTERVIEW, OFFER, REJECTED, GHOSTED
      last_update_date: datetime
      history_log: JSON          # List of events
  ```

#### Finance Table
- [ ] Create `Transaction` model:
  ```python
  class Transaction(Base):
      __tablename__ = "finance"
      
      id: int              # Primary Key
      merchant: str        # e.g., "Uber"
      amount: float        # e.g., 24.99
      currency: str        # e.g., "USD"
      category: str        # e.g., "Transport"
      date: datetime
  ```

#### Database Setup
- [ ] Create `init_db()` function to create tables
- [ ] Create `get_session()` context manager

---

### `operations.py` - State Manager

#### Job Upsert Logic (Critical!)
- [ ] Implement `process_job_update(job_data: JobData)`:
  1. Normalize company name (remove "Inc", "Ltd", lowercase)
  2. Search DB for existing application (fuzzy match)
  3. If found → UPDATE status, append to history
  4. If not found → INSERT new record

- [ ] Handle edge cases:
  - [ ] Rejection before Application (create record anyway)
  - [ ] Same status received twice (dedupe)
  - [ ] Company name variations ("Google Inc" vs "Google Recruitment")

#### Finance Insert Logic
- [ ] Implement `add_transaction(finance_data: FinanceData)`
- [ ] Deduplicate based on (merchant, amount, date)

#### Query Functions
- [ ] `get_all_jobs() -> List[Job]`
- [ ] `get_jobs_by_status(status: str) -> List[Job]`
- [ ] `get_transactions_by_month(year: int, month: int) -> List[Transaction]`
- [ ] `get_spending_by_category() -> Dict[str, float]`

---

## Testing Goals
- [ ] Run script → Check DB → See rows populated
- [ ] Test "Rejection before Application" edge case
- [ ] Test fuzzy matching with company name variants

---

## Dependencies
- `sqlalchemy`
- `rapidfuzz` (for fuzzy string matching)
