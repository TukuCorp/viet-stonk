"""VinaCapital onshore funds (VEOF/VESAF/VMEEF) -> fund_nav.

Live-verified 2026-12-06: the fund pages' "NAV/Unit as of <date> <value>" block
is stale (13/6/2022 on all three funds; the VMEEF page even repeats VESAF's
values, from before VMEEF's 2023 inception), so parse() deliberately ingests
NOTHING from HTML pages. Current NAVs live in the linked daily NAV report
XLSX files ("REPORT ON CHANGE OF NET ASSET VALUE", appendix XXIV): each daily
file states "As at <nav_date>" and row 1.3 ("per Fund Certificate") carries
NAV/unit for this period. Filing date = nav_date + 1 calendar day and the
upload URL is deterministic per fund (VEOF: ``BC_Ngay_Ky-so``, VESAF/VMEEF:
``BC_Daily``), which is what plan() emits. Publication days are irregular
(no Saturday files in Oct/Nov 2026 samples; Sunday files exist), so
candidates for non-publication days 404 live and the archiver isolates those
per-request failures. Weekly (``BC_Tuan``) and monthly files are NOT
requested: the weekly template reuses row labels with different meanings
(verified live, its row 1.3 is not NAV/unit). The XLSX is parsed with the
stdlib zip/XML stack only (no openpyxl dependency). Fund pages are still
planned so their raw HTML is archived as discovery evidence.
known_at = NAV date + 1 business day, 09:00 ICT (via fund_nav_frame).
"""

import io
import re
import zipfile
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta

import pandas as pd

from vnq.sources._helpers import fund_nav_frame
from vnq.sources._types import Raw, Request

FUNDS = ("VEOF", "VESAF", "VMEEF")
PAGE_URL_TEMPLATE = "https://vinacapital.com/investment-solutions/onshore-funds/{slug}/"
UPLOADS_URL = "https://vinacapital.com/wp-content/uploads"

_XLSX_NAME = {
    # Verified live 2026-12-06 for nav dates across 2024-2026.
    "VEOF": "{filing:%Y%m%d}_VEOF_BC_Ngay_Ky-so_{nav:%Y%m%d}.xlsx",
    "VESAF": "{filing:%Y%m%d}_VESAF_BC_Daily_{nav:%Y%m%d}.xlsx",
    "VMEEF": "{filing:%Y%m%d}_VMEEF_BC_Daily_{nav:%Y%m%d}.xlsx",
}

_NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
_MONTHS = {m: i for i, m in enumerate(
    ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), start=1
)}
_AS_AT_RE = re.compile(r"As at (\d{1,2}) ([A-Z][a-z]{2}) (\d{4})")
_AS_AT_VN_RE = re.compile(r"Tại ngày (\d{1,2}) tháng (\d{1,2}) năm (\d{4})")
_FUND_CODE_RE = re.compile(r"VINACAPITAL-(VEOF|VESAF|VMEEF)", re.IGNORECASE)


def _xlsx_url(fund: str, nav_date: date) -> str:
    filing = nav_date + timedelta(days=1)
    name = _XLSX_NAME[fund].format(filing=filing, nav=nav_date)
    return f"{UPLOADS_URL}/{filing:%Y/%m}/{name}"


def _col_index(cell_ref: str) -> int:
    letters = re.match(r"[A-Z]+", cell_ref or "")
    if not letters:
        return -1
    idx = 0
    for ch in letters.group(0):
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1  # 0-based


def _sheet_rows(zf: zipfile.ZipFile, shared: list[str]) -> list[dict[int, object]]:
    """First worksheet as rows of {col_index: value} (shared strings resolved)."""
    workbook = ET.fromstring(zf.read("xl/workbook.xml"))
    rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    # Relationship elements live in the package (not spreadsheetml) namespace.
    relmap = {
        rel.get("Id"): rel.get("Target")
        for rel in rels
        if rel.tag.rsplit("}", 1)[-1] == "Relationship"
    }
    sheet = workbook.find(".//m:sheet", _NS)
    target = relmap[sheet.get("{http://schemas.openxmlformats.org/officeDocument/"
                               "2006/relationships}id")]
    path = target.lstrip("/")
    if not path.startswith("xl/"):
        path = "xl/" + path
    root = ET.fromstring(zf.read(path))
    rows: list[dict[int, object]] = []
    for row_el in root.findall(".//m:row", _NS):
        row: dict[int, object] = {}
        for cell in row_el.findall("m:c", _NS):
            col = _col_index(cell.get("r", ""))
            if col < 0:
                continue
            kind = cell.get("t", "")
            value_el = cell.find("m:v", _NS)
            if kind == "inlineStr":
                text = "".join(t.text or "" for t in cell.findall(".//m:t", _NS))
                row[col] = text
            elif value_el is None or value_el.text is None:
                continue
            elif kind == "s":
                row[col] = shared[int(float(value_el.text))]
            elif kind in ("str", "e"):
                row[col] = value_el.text
            else:
                try:
                    row[col] = float(value_el.text)
                except ValueError:
                    row[col] = value_el.text
        if row:
            rows.append(row)
    return rows


def _shared_strings(zf: zipfile.ZipFile) -> list[str]:
    try:
        root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    except KeyError:
        return []
    return [
        "".join(t.text or "" for t in si.findall(".//m:t", _NS))
        for si in root.findall("m:si", _NS)
    ]


def parse_daily_xlsx(content: bytes) -> tuple[date, float, str | None] | None:
    """(nav_date, nav_per_certificate, fund_hint) from a daily report, else None.

    Returns None for non-daily templates (weekly/monthly lack the daily
    "As at" header) rather than guessing at shifted row meanings.
    """
    try:
        zf = zipfile.ZipFile(io.BytesIO(content))
        rows = _sheet_rows(zf, _shared_strings(zf))
    except (zipfile.BadZipFile, KeyError, ET.ParseError, ValueError, IndexError):
        return None
    texts = [str(v) for row in rows for v in row.values() if isinstance(v, str)]
    joined = "\n".join(texts)
    nav_date: date | None = None
    match = _AS_AT_RE.search(joined)
    if match and match.group(2) in _MONTHS:
        nav_date = date(int(match.group(3)), _MONTHS[match.group(2)], int(match.group(1)))
    else:
        vn = _AS_AT_VN_RE.search(joined)
        if vn:
            nav_date = date(int(vn.group(3)), int(vn.group(2)), int(vn.group(1)))
    if nav_date is None:
        return None
    fund_match = _FUND_CODE_RE.search(joined)
    fund_hint = fund_match.group(1).upper() if fund_match else None
    for row in rows:
        string_cols = {c: v for c, v in row.items() if isinstance(v, str)}
        if not any(v.strip() == "1.3" for v in string_cols.values()):
            continue
        criteria = [c for c, v in string_cols.items() if "per Fund Certificate" in v]
        if not criteria:
            continue
        for col in sorted(row):
            if col > criteria[0] and isinstance(row[col], (int, float)):
                return nav_date, float(row[col]), fund_hint
    return None


class VinacapitalSource:
    name = "vinacapital"

    def plan(self, since: date, now: datetime) -> list[Request]:
        reqs: list[Request] = [
            Request(
                source=self.name,
                url=PAGE_URL_TEMPLATE.format(slug=fund.lower()),
                fixture=f"{fund.lower()}.html",
                meta={"fund": fund, "kind": "html"},
            )
            for fund in FUNDS
        ]
        # Daily-report candidates: filing is nav_date + 1 day, so the latest
        # reachable nav_date is yesterday. Irregular publication days 404 and
        # are isolated per-request by the archiver.
        nav_date = since
        last_nav_date = now.date() - timedelta(days=1)
        while nav_date <= last_nav_date:
            for fund in FUNDS:
                reqs.append(
                    Request(
                        source=self.name,
                        url=_xlsx_url(fund, nav_date),
                        fixture=f"{fund.lower()}_{nav_date.isoformat()}.xlsx",
                        meta={"fund": fund, "nav_date": nav_date.isoformat(), "kind": "xlsx"},
                    )
                )
            nav_date += timedelta(days=1)
        return reqs

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        if raw.content[:2] != b"PK":
            # Fund page HTML: archived raw, but the stale 2022 NAV block is
            # deliberately not ingested (see module docstring).
            return {"fund_nav": fund_nav_frame([], raw.fetched_at)}
        parsed = parse_daily_xlsx(raw.content)
        if parsed is None:
            return {"fund_nav": fund_nav_frame([], raw.fetched_at)}
        nav_date, nav, fund_hint = parsed
        fund = str(raw.meta.get("fund") or "").upper()
        if fund not in FUNDS:
            url_match = re.search(r"_(VEOF|VESAF|VMEEF)[_.]", raw.url) or _FUND_CODE_RE.search(
                raw.url
            )
            fund = (url_match.group(1).upper() if url_match else "") or (fund_hint or "")
        if fund not in FUNDS:
            return {"fund_nav": fund_nav_frame([], raw.fetched_at)}
        return {"fund_nav": fund_nav_frame([(fund, nav_date, nav)], raw.fetched_at)}
