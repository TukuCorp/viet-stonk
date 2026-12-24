"""The masterplan is pushed to a public repo: no email addresses, and no claim of an approval that was not given."""
import re
from pathlib import Path

page = Path("reports/masterplan.html").read_text(encoding="utf-8")
state = Path("reports/masterplan.state.json").read_text(encoding="utf-8")
emails = re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", page + state)
draft = "Draft (unapproved)" in page and "Approved by you" not in page
print(f"emails={len(emails)} draft={draft}")
raise SystemExit(bool(emails) or not draft)
