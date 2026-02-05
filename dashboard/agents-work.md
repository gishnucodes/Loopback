# Dashboard Module - Work Tracker

## Purpose
Streamlit-based UI to visualize job applications and spending data.

## Phase: 4 (Week 4) - "The Face"

---

## Pending Work

### `app.py` - Streamlit Application

#### Layout & Navigation
- [ ] Create main app structure with sidebar
- [ ] Implement tab navigation:
  - Tab 1: Job Pipeline
  - Tab 2: Spending Analytics
  - Tab 3: Settings (future)

---

#### Tab 1: Job Pipeline (Kanban Style)
- [ ] Create Kanban columns:
  - [ ] APPLIED
  - [ ] INTERVIEW
  - [ ] OFFER
  - [ ] REJECTED
  - [ ] GHOSTED
- [ ] Display job cards with:
  - [ ] Company name
  - [ ] Role title
  - [ ] Last update date
  - [ ] Click to expand history
- [ ] Add summary stats:
  - [ ] Total applications
  - [ ] Response rate
  - [ ] Interview conversion rate

---

#### Tab 2: Spending Analytics
- [ ] Monthly spending bar chart
- [ ] Spending by category pie chart
- [ ] Transaction list with filters:
  - [ ] Date range
  - [ ] Category
  - [ ] Merchant search
- [ ] Running total / balance display

---

#### Styling & UX
- [ ] Apply consistent color scheme
- [ ] Add loading states
- [ ] Responsive layout

---

## Testing Goals
- [ ] Nice UI to view data
- [ ] All charts render correctly with sample data
- [ ] Works with empty database (show onboarding message)

---

## Dependencies
- `streamlit`
- `plotly` or `altair` (for charts)
- `pandas` (for data manipulation)
