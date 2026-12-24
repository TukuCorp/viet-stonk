"""The masterplan is pushed to a public repo: no email addresses, and the vision the owner approved on 2026-12-24."""
import re
from pathlib import Path

page = Path("reports/masterplan.html").read_text(encoding="utf-8")
state = Path("reports/masterplan.state.json").read_text(encoding="utf-8")
emails = re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", page + state)
approved = "Approved by you" in page and "Draft (unapproved)" not in page
print(f"emails={len(emails)} approved={approved}")
raise SystemExit(bool(emails) or not approved)
