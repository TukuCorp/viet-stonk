"""Filings sorted by type from their titles. Titles copy real wording; every name and code is made up."""

from datetime import datetime, timedelta

import pandas as pd
import pytest

from vnq.cli import main
from vnq.filing_types import UNSORTED, type_of
from vnq.sources._helpers import ICT
from vnq.store import Store

BOARD = "board resolution, subject not given or other"
DONE, PLANNED = "insider or large holder: trade done", "insider or large holder: trade planned"


@pytest.mark.parametrize(("title", "kind"), [
    ("AAA: Báo cáo tài chính quý 2/2024 (công ty mẹ)", "financial statements"),
    ("AAA: Giải trình chênh lệch LNST Q4/2023 so với cùng kỳ", "result or audit opinion explained"),
    ("AAA: Ký hợp đồng kiểm toán BCTC 2024", "auditor chosen"),
    ("AAA: Nhắc nhở chậm CBTT BCTC quý 1/2024", "trading status or late filing"),
    ("AAA: Nghị quyết Hội đồng quản trị", BOARD),
    ("AAA: Nghị quyết HĐQT về việc vay vốn tại ngân hàng", "loans and guarantees"),
    ("AAA: Nghị quyết HĐQT về việc phát hành cổ phiếu để trả cổ tức", "dividend"),
    ("AAA: Báo cáo quản trị công ty năm 2023", "governance report"),
    ("AAA: Thông báo giao dịch cổ phiếu của người nội bộ Nguyễn Văn A", PLANNED),
    ("AAA: Báo cáo kết quả giao dịch cổ phiếu của người nội bộ Nguyễn Văn A", DONE),
    # HNX and UPCOM name the person and the post first; the post must not decide the type
    ("AAA: Nguyễn Văn A - Ủy viên HĐQT, Tổng Giám đốc - đăng ký mua 5.000 CP", PLANNED),
    ("AAA: Nguyễn Văn A - Trưởng Ban kiểm soát - đã bán 0 CP", DONE),
    ("AAA: Thay đổi nhân sự - Trưởng Ban kiểm soát", "people"),  # not "under control", a trading status
    ("AAA: Quyết định chuyển sang diện kiểm soát", "trading status or late filing"),
    ("AAA: Nghị quyết HĐQT về việc cho thuê kho", BOARD),  # thuê is a lease, not thuế, a tax
    ("AAA: Quyết định của Cục Thuế TP.HCM", "penalty, tax or court"),
    ("AAA: Thông báo địa chỉ mới của công ty TNHH tại TP.HCM", "company papers"),  # TP is a city, not a bond
    ("AAA124001: Ngày đăng ký cuối cùng thực hiện quyền chi trả lãi kỳ 03", "bonds"),
    ("EAAA: Thông báo thay đổi giá trị tài sản ròng ngày 21/07/2024", "fund notices"),
    ("Thông báo phát hành chứng quyền có bảo đảm Chứng quyền.AAA.X.M.CA.T.30", "covered warrants"),
    ("AAA: Phúc đáp công văn số 12", UNSORTED),
])
def test_a_title_gets_its_type(title, kind) -> None:
    assert type_of(title) == kind


def test_the_counts_add_up_and_days_are_vietnam_days(tmp_path, capsys) -> None:
    at = [datetime(2024, 1, 1, 0, 30, tzinfo=ICT), datetime(2024, 2, 1, 9, tzinfo=ICT), datetime(2024, 12, 31, 23, tzinfo=ICT),
          datetime(2025, 1, 1, 0, 30, tzinfo=ICT)]  # the first is still 2023 in UTC; the last is outside
    titles = ["AAA: Báo cáo thường niên 2023", "BBB: Báo cáo thường niên 2023", "AAA: Phúc đáp công văn số 12", "AAA: Thay đổi nhân sự"]
    rows = pd.DataFrame([{
        "ticker": title[:3], "exchange": "HNX" if title[0] == "B" else "HOSE", "title": title, "org": "", "excerpt": "", "url": f"https://f/{n}",
        "published_at": when, "known_at": when, "fetched_at": at[-1] + timedelta(days=1),
    } for n, (when, title) in enumerate(zip(at, titles, strict=True))])
    Store(tmp_path).ingest("filings", rows, None)

    command = ["filing-types", "--since", "2024-01-01", "--until", "2024-12-31", "--root", str(tmp_path)]
    assert main(command) == 0
    out = [line.split() for line in capsys.readouterr().out.splitlines()]
    assert ["HNX", "HOSE", "total"] in out and ["2024-01", "2024-02", "2024-12", "total"] in out
    assert ["annual", "or", "sustainability", "report", "1", "1", "2"] in out
    assert ["total", "1", "2", "3"] in out and ["total", "1", "1", "1", "3"] in out
    assert out[-1] == ["unsorted:", "1", "of", "3", "(33.3%)"]

    command[2:5] = ["2023-01-01", "--until", "2023-12-31"]
    assert main(command) == 2, "no filings in the window"
