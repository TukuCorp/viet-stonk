"""SSC disclosure portal (congbothongtin.ssc.gov.vn) listing -> filings.

The portal table columns are: STT | San niem yet | MCK | Ten bao cao | Don vi |
Trich yeu | Thoi gian gui | Tai ve. known_at = the SSC publish timestamp ("Thoi gian
gui"); the portal shows dates (DD/MM/YYYY, sometimes with a time), so a bare date is
taken as 00:00 ICT that day.

Live probe 2026-12-06 (vnq-sources-fix): ``congbothongtin.ssc.gov.vn`` is still
DNS-unreachable from this host — ``socket.getaddrinfo`` and urllib both fail with
``gaierror [Errno 11001] getaddrinfo failed`` (http and https). ``ssc.gov.vn`` /
``www.ssc.gov.vn`` DO resolve (103.3.252.109) but serve only the ADF WebCenter
JavaScript shell (``/webcenter/portal/ubck``, ~6.7 KB) containing no disclosure
table, so there is no live listing to capture. The golden fixture therefore
remains representative rows in the documented column structure; re-capture a
live fixture when the disclosure host resolves.
"""

import re
from datetime import date, datetime
from html.parser import HTMLParser

import pandas as pd

from vnq.sources._helpers import ICT
from vnq.sources._types import Raw, Request

URL = "https://congbothongtin.ssc.gov.vn/"


class _TableParser(HTMLParser):
    """Collects table rows as (text, href) cells."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[tuple[str, str]]] = []
        self._row: list[tuple[str, str]] | None = None
        self._cell_text: list[str] | None = None
        self._cell_href = ""

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell_text = []
            self._cell_href = ""
        elif tag == "a" and self._cell_text is not None:
            self._cell_href = dict(attrs).get("href", "") or self._cell_href

    def handle_data(self, data):
        if self._cell_text is not None:
            self._cell_text.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell_text is not None and self._row is not None:
            self._row.append((" ".join("".join(self._cell_text).split()), self._cell_href))
            self._cell_text = None
        elif tag == "tr" and self._row is not None:
            if self._row:
                self.rows.append(self._row)
            self._row = None


def _publish_stamp(text: str) -> datetime | None:
    text = text.strip()
    for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).replace(tzinfo=ICT)
        except ValueError:
            continue
    return None


class SscFilingsSource:
    name = "ssc_filings"

    def plan(self, since: date, now: datetime) -> list[Request]:
        return [Request(source=self.name, url=URL, fixture="list.html")]

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        parser = _TableParser()
        parser.feed(raw.content.decode("utf-8", errors="replace"))
        records = []
        for row in parser.rows:
            if len(row) < 7:
                continue
            ticker = row[2][0].strip()
            published_at = _publish_stamp(row[6][0])
            if published_at is None or not re.fullmatch(r"[A-Za-z0-9]{2,12}", ticker):
                continue  # header / non-data rows
            url = row[7][1] if len(row) > 7 and row[7][1] else URL
            records.append(
                {
                    "ticker": ticker,
                    "exchange": row[1][0],
                    "title": row[3][0],
                    "org": row[4][0],
                    "excerpt": row[5][0],
                    "url": url,
                    "published_at": published_at,
                    "known_at": published_at,
                    "fetched_at": raw.fetched_at,
                }
            )
        df = pd.DataFrame(
            records,
            columns=[
                "ticker", "exchange", "title", "org", "excerpt", "url",
                "published_at", "known_at", "fetched_at",
            ],
        )
        if len(df):
            for col in ("published_at", "known_at", "fetched_at"):
                df[col] = pd.to_datetime(df[col], utc=True).dt.tz_convert(ICT)
            df = df.sort_values(by=["published_at"], kind="stable").reset_index(drop=True)
        return {"filings": df}
