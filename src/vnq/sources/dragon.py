"""Dragon Capital latest NAV snapshot (api.dragoncapital.com.vn/nav/getAllLatestNav.php).

The endpoint returns only the latest NAV per fund, so the weekly archive accumulates
history snapshot by snapshot (raw payloads are immutable in the store).
known_at = NAV date + 1 business day, 09:00 ICT. Entries with empty nav_date/nav_ccq
(e.g. DCBA in the captured fixture) are skipped.
"""

import json
from datetime import date, datetime

import pandas as pd

from vnq.sources._helpers import fund_nav_frame
from vnq.sources._types import Raw, Request

URL = "https://api.dragoncapital.com.vn/nav/getAllLatestNav.php"


class DragonSource:
    name = "dragon"

    def plan(self, since: date, now: datetime) -> list[Request]:
        return [Request(source=self.name, url=URL, fixture="latest.json")]

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        payload = json.loads(raw.content.decode("utf-8"))
        rows: list[tuple[str, date, float]] = []
        for fund, entry in payload.items():
            if not isinstance(entry, dict):
                continue
            nav_date_raw = (entry.get("nav_date") or "").strip()
            nav_raw = (entry.get("nav_ccq") or "").strip() if isinstance(entry.get("nav_ccq"), str) else entry.get("nav_ccq")
            if not nav_date_raw or nav_raw in (None, ""):
                continue
            try:
                nav = float(str(nav_raw).replace(",", ""))
                nav_date = pd.to_datetime(nav_date_raw).date()
            except (TypeError, ValueError):
                continue
            rows.append((str(entry.get("trade_code") or fund), nav_date, nav))
        return {"fund_nav": fund_nav_frame(rows, raw.fetched_at)}
