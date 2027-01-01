"""Sorts exchange filings into types from their titles alone. No prices, and no view on which types matter.

The first rule that matches wins, so the order is part of the rules: what a filing is about comes before its
form. "Board resolution on a share issue" is a share issue; "board resolution no. 12" is only a resolution.
"""

import re
import unicodedata
from datetime import date

import pandas as pd

from vnq.sources._helpers import ICT

UNSORTED = "unsorted"
_RULES = [(name, re.compile(pattern)) for name, pattern in (
    ("insider or large holder: trade done", r"\bda (mua|ban) [\d.,]+ (cp|ccq|co phieu|quyen)"),
    ("insider or large holder: trade planned", r"\b(dang ky|dk) (mua|ban) [\d.,]+ (cp|ccq|co phieu|quyen)"),
    ("covered warrants", r"chung quyen|\bcw\b"),
    ("fund notices", r"tai san rong|\bnav\b|co cau hoan doi|giao dich hoan doi|chi so tham chieu|bao cao hoat dong dau tu|\betf\b"
                     r"|quan ly quy nam|dai dien quy|chung chi quy(?!.*(noi bo|lien quan|clq))"),
    ("dealers' own trading", r"tu doanh"),
    ("foreign ownership", r"(nha dau tu|ndt|so huu|ty le).*nuoc n?goai|\bshnn\b"),
    ("price move explained", r"(giai trinh|cong van).*(\bgia (co phieu|cp|chung khoan)|tang tran|giam san|tran lien tiep|san lien tiep)"),
    ("trading status or late filing", r"canh bao|(dien|bi|ra khoi) kiem soat|han che (giao dich|gd)|(tam ngung|dinh chi|ngung|tam dung) (giao dich|gd)"
                                      r"|(trang thai|tinh trang) (chung khoan|co phieu)|giao dich ky quy|giao dich tro lai|cham (cong bo|cbtt|nop)|nhac nho"),
    ("result or audit opinion explained", r"giai trinh|y kien kiem toan|ngoai tru"),
    ("auditor chosen", r"(hop dong|\bhd\b|lua chon|chon|don vi|cong ty|thay doi)( \S+){0,6} (kiem toan|soat xet)"),
    ("financial statements", r"bao cao (tinh hinh )?tai chinh|\bbctc\w*|tinh hinh tai chinh|ty le an toan|an toan tai chinh"),
    ("annual or sustainability report", r"bao cao thuong nien|\bbctn\b|phat trien ben vung|moi truong,? (va )?xa hoi"),
    ("governance report", r"(bao cao|\bbc\b).{0,30}(?<!dong )quan tri|\b(bc)?qtct\b"),
    ("bonds", r"trai phieu|\btp(dn|rl|cd)\b|trai chu|\b[a-z]{3,4}\d{6,7}\b|lai ky|ky tinh lai|goc,? (va )?lai|thanh toan lai"),
    ("insider or large holder: trade done", r"ket qua (giao dich|gd|chao mua|thuc hien quyen mua)|bao cao giao dich (co phieu|cp)|\bkqgd\b"),
    ("insider or large holder: trade planned", r"(thong bao|dang ky) (giao dich|gd|mua|ban) .*(noi bo|lien quan|clq|co dong|cong doan)"
                                               r"|thong bao giao dich (cua (ong|ba)|co phieu)|chao mua cong khai"),
    ("large holder's stake", r"co dong lon|(thay doi|bao cao) (ve )?(ty le )?so huu|khong con giu 5"),
    ("shares bought back", r"co phieu quy|mua lai (co phieu|cp)"),
    ("share count", r"thay doi (so luong|khoi luong|sl) (co phieu|cp)|(so luong|khoi luong).*(luu hanh|quyen bieu quyet)"),
    ("dividend", r"co tuc"),
    ("new shares", r"phat hanh (them )?(co phieu|cp|rieng le|quyen)|chao ban|\besop\b|tang von|co phieu thuong|ban cao bach|quyen mua"),
    ("shareholder meeting", r"dai hoi|\bdhd?cd|\bdhd\b|\bdhtn|\bdhbt|lay y kien|(?<!co )phieu bieu quyet|hop co dong"),
    ("people", r"nhan su|(bo|mien|tu|bai|kiem|dam) nhiem|tu chuc|(nguoi|uy quyen) (duoc )?(uy quyen )?(thuc hien )?(cong bo|cbtt)|nguoi dai dien"
               r"|dai dien (theo )?phap luat|giu chuc|chuc (vu|danh)|thoi viec|nghi huu|\bbau\b|ke toan truong|thu ky|danh sach.*noi bo|tu tran|phu trach"
               r"|ung (cu )?vien|uy quyen cho (ong|ba)"),
    ("listing and registration", r"niem yet|dang ky (giao dich|gd|chung khoan|luu ky)|\bdk(gd|ck)\b|ngay giao dich|luu ky|chuyen san|chuyen nhuong tu do"
                                 r"|han che chuyen nhuong"),
    ("penalty, tax or court", r"xu phat|xu ly|vi pham|cuc thue|(ve|tien|no|toan|thu) thue|truy thu|thanh tra|khoi to|toa an|\btand\b|ban an|cuong che|thi hanh an"),
    ("company papers", r"giay (chung nhan|phep|xac nhan|dang ky|dkdn|dkkd|cn)|\bg?cndkd?[nk]\w*|\bdk(kd|dn)\b|dieu le|quy che|dia chi|dia diem"
                       r"|tru so|con dau|ten cong ty|doi ten|nganh,? nghe|mau dau|logo|website|noi dung dang ky|dai chung|dang ky (doanh nghiep|kinh doanh)"
                       r"|mo hinh|thong tin dien tu"),
    ("record date", r"ngay (dang ky|dk) cuoi cung|\bndkcc\b|chot danh sach"),
    ("deals with related parties", r"ben (co )?lien quan|nguoi (co )?lien quan|\bn?clq\b|giao dich (voi|giua)"),
    ("loans and guarantees", r"\bvay\b|tin dung|bao lanh|the chap|han muc|cap von"),
    ("business plans and results", r"ke hoach|ket qua (kinh doanh|sxkd|kd|hoat dong|san xuat)|\bkqkd\b|\bsxkd\b|loi nhuan|doanh thu"),
    ("investments and units", r"gop (them )?von|von gop|thanh lap|cong ty (con|lien ket)|chi nhanh|van phong dai dien|(?<!cp )(?<!phan )(?<!ctcp )(?<!doan )dau tu"
                              r"|du an|chuyen nhuong|thoai von|giai the|sap nhap|mua co phan|ban dau gia|thanh ly|phong giao dich"),
    ("contracts", r"hop dong|trung thau|goi thau"),
    ("board resolution, subject not given or other", r"nghi quyet|quyet dinh|\bnq\b|hdqt|bien ban|hoi dong quan tri"),
)]


def normal(title: str) -> str:
    """Lower case without accents or a leading stock code, so one pattern covers every spelling."""
    flat = unicodedata.normalize("NFD", title.lower()).replace("đ", "d")
    plain = " ".join("".join(c for c in flat if unicodedata.category(c) != "Mn").split())
    return re.sub(r"^(ngay \S+ )?[a-z0-9]{3,10}\s*[:\-]\s*", "", plain)


def type_of(title: str) -> str:
    """The type of one filing; UNSORTED when no rule fits."""
    plain = normal(title)
    return next((name for name, pattern in _RULES if pattern.search(plain)), UNSORTED)


def sort_filings(rows: pd.DataFrame, since: date, until: date) -> pd.DataFrame:
    """The filings printed from `since` to `until`, Vietnam time, with their type and month."""
    at = pd.to_datetime(rows["published_at"], utc=True).dt.tz_convert(ICT)
    inside = (at.dt.date >= since) & (at.dt.date <= until)
    return rows.assign(type=rows["title"].map(type_of), month=at.dt.strftime("%Y-%m"))[inside]


def describe(rows: pd.DataFrame) -> list[str]:
    """Counts per type by exchange and by month, and the share left unsorted, as lines to print."""
    lines = []
    for column in ("exchange", "month"):
        table = pd.crosstab(rows["type"], rows[column], margins=True, margins_name="total")
        types = table.drop(index="total").sort_values("total", ascending=False, kind="stable").index
        lines += [*table.loc[[*types, "total"]].rename_axis(index="type", columns=None).to_string().splitlines(), ""]
    left = int((rows["type"] == UNSORTED).sum())
    return [*lines, f"unsorted: {left} of {len(rows)} ({left / len(rows):.1%})"]
