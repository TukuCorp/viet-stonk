"""VnExpress business RSS -> news. known_at = RSS pubDate, else fetched_at."""

import re
import xml.etree.ElementTree as ET
from datetime import date, datetime
from email.utils import parsedate_to_datetime

import pandas as pd

from vnq.sources._helpers import ICT
from vnq.sources._types import Raw, Request

URL = "https://vnexpress.net/rss/kinh-doanh.rss"


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=ICT)


class VnexpressRssSource:
    name = "vnexpress_rss"

    def plan(self, since: date, now: datetime) -> list[Request]:
        return [Request(source=self.name, url=URL, fixture="kinh-doanh.rss")]

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        root = ET.fromstring(raw.content)
        records = []
        for item in root.iter("item"):
            link = (item.findtext("link") or "").strip()
            pub_raw = (item.findtext("pubDate") or "").strip()
            try:
                published_at = _aware(parsedate_to_datetime(pub_raw)) if pub_raw else raw.fetched_at
            except (TypeError, ValueError):
                published_at = raw.fetched_at
            description = item.findtext("description") or ""
            summary = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", description)).strip()[:500]
            records.append(
                {
                    "title": (item.findtext("title") or "").strip(),
                    "url": link,
                    "summary": summary,
                    "published_at": published_at,
                    "known_at": published_at,
                    "fetched_at": raw.fetched_at,
                }
            )
        df = pd.DataFrame(
            records, columns=["title", "url", "summary", "published_at", "known_at", "fetched_at"]
        )
        if len(df):
            df["published_at"] = pd.to_datetime(df["published_at"], utc=True).dt.tz_convert(ICT)
            df["known_at"] = pd.to_datetime(df["known_at"], utc=True).dt.tz_convert(ICT)
            df["fetched_at"] = pd.to_datetime(df["fetched_at"], utc=True).dt.tz_convert(ICT)
            df = df.sort_values(by=["published_at"], kind="stable").reset_index(drop=True)
        return {"news": df}
