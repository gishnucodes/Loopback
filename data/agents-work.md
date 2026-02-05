# Data Module - Work Tracker

## Purpose
Store the SQLite database file. This directory should be gitignored to protect user privacy.

---

## Pending Work

### Database Setup
- [ ] Ensure `user_data.db` is created on first run
- [ ] Add `.gitkeep` file to preserve directory in git
- [ ] Verify `.gitignore` excludes `*.db` files

### Security Considerations
- [ ] Document that no user data should ever be committed
- [ ] Consider adding encryption-at-rest option for future

---

## Notes
- Database file: `user_data.db`
- Created automatically by SQLAlchemy on first run
- Contains `jobs` and `finance` tables
