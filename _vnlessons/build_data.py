"""Builds data.json from facts.py sources that passed url_check.csv. Every figure here was needle-checked
on its cited page (urlcheck/needles.py). Usage: python -X utf8 build_data.py"""
import csv, json, sys
from datetime import date
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
H = Path(__file__).parent
sys.path.insert(0, str(H))
import facts  # noqa: E402  (populates facts.S)

passed = {int(r["id"]) for r in csv.DictReader(open(H / "url_check.csv", encoding="utf-8")) if r["result"] == "PASS"}


def months(a, b):
    return round((b - a).days / 30.44, 1)


def ep(name, short, peak, pd, trough, td, back, trigger, src, dd=None, peak_txt=None):
    e = dict(name=name, short=short, peak=peak, peak_date=pd.strftime("%d %b %Y"), trough=trough,
             trough_date=td.strftime("%d %b %Y"), months_to_trough=months(pd, td), trigger=trigger, src=src)
    if back:
        e["recover"] = back.strftime("%b %Y")
        e["recover_m"] = months(td, back)  # trough to back-above-prior-peak
    else:
        e["recover"] = "not yet" if td.year == 2026 else "n/a"
    if dd is not None:
        e["dd"] = dd
    if peak_txt:
        e["peak_txt"] = peak_txt
    return e


D = date
episodes = [
    ep("2007-09 bubble and global crisis", "2007-09", 1170.67, D(2007, 3, 12), 235.50, D(2009, 2, 24), D(2018, 3, 22),
       "Post-WTO bubble, SBV tightening, then the global crisis", [1, 2, 3]),
    ep("2011 inflation and bank stress", "2011", 522.59, D(2011, 2, 9), 351.55, D(2011, 12, 30), None,
       "CPI shock and tight money", [4]),
    ep("2018 trade-war de-rating", "2018", 1204.33, D(2018, 4, 9), 878.22, D(2019, 1, 3), D(2021, 4, 1),
       "Fed hikes and US-China trade war after a melt-up", [5, 75, 6]),
    ep("2020 Covid crash", "2020", 991.46, D(2020, 1, 22), 659.21, D(2020, 3, 24), D(2020, 11, 24),
       "Lockdowns and global risk-off", [74, 7, 76]),
    ep("2022 bond and property shock", "2022", 1528.57, D(2022, 1, 6), 911.90, D(2022, 11, 15), D(2025, 7, 25),
       "Tan Hoang Minh and Van Thinh Phat bond fraud, SCB run, rate hikes", [9, 10]),
    ep("2025 reciprocal-tariff shock", "2025", 1318.4, D(2025, 4, 3), 1094.3, D(2025, 4, 9), None,
       "US 46% reciprocal tariff; 17% fall in five sessions", [11], dd=-17.0, peak_txt="pre-shock (3 Apr)"),
    ep("2026 Section 301 drawdown", "2026", 1927.94, D(2026, 5, 18), 1629.68, D(2026, 11, 26), None,
       "USTR Section 301 proposal, rising rates, foreign selling", [12, 13, 14]),
]
episodes[5]["recover"] = "weeks (tariff pause)"

# Broker year-end targets vs actual close; ranges at midpoint.
C22, C23, C24, C25 = (1007.09, 9), (1129.93, 80), (1266.78, 80), (1784.49, 19)
sb_rows = [("VNDIRECT", 2022, 1500, C22, 40), ("Vietcap", 2022, 1450, C22, 41), ("PSI", 2022, 1700, C22, 42),
           ("BSC", 2023, 1028, C23, 43), ("ACBS", 2023, 1217, C23, 44),
           ("PHS", 2024, 1460, C24, 45), ("VNDIRECT", 2024, 1425, C24, 45), ("MBS", 2024, 1365, C24, 45), ("SSI", 2024, 1325, C24, 45),
           ("BSC", 2025, 1436, C25, 46), ("VNDIRECT", 2025, 1450, C25, 46), ("SSI", 2025, 1450, C25, 46),
           ("VCBS", 2025, 1555, C25, 46), ("MBS", 2025, 1410, C25, 46), ("VPBankS", 2025, 1410, C25, 46), ("HSC", 2025, 1468, C25, 49)]
scoreboard = [dict(desk=d, year=y, target=t, actual=a, src=[s, cs]) for d, y, t, (a, cs), s in sb_rows]

views = [dict(who="SSI", base=1940, low=1940, high=1940, metric="VN-Index 2027", unit="VN-Index points", date="Oct 2026", src=[51]),
         dict(who="SHS", base=1950, low=1900, high=2000, metric="VN-Index 2027", unit="VN-Index points", date="Oct 2026", src=[52]),
         dict(who="HSC (12M)", base=2055, low=2055, high=2055, metric="VN-Index 12M", unit="VN-Index points", date="Jun 2026", src=[55]),
         dict(who="Vietcap", base=2280, low=2280, high=2280, metric="VN-Index 2027", unit="VN-Index points", date="Jun 2026", src=[54])]

gdp = [8.02, 7.09, 5.05, 8.02, 2.58, 2.91, 7.02, 7.08, 6.81, 6.21, 6.68, 5.98, 5.42, 5.25, 6.24][::-1]
cred = [19.01, 15.09, 13.79, 14.17, 13.61, 12.17, 13.65, 10.74, 18.24, 18.25, 17.26, 14.16, 12.52, 8.91, 10.90][::-1]
macro = dict(years=list(range(2011, 2026)), bar=dict(label="Credit growth", data=cred, unit="credit growth %"),
             line=dict(label="Real GDP growth", data=gdp, unit="GDP growth %"), src=[16])

A, S_, X = "Agree", "Split", "Against"
matrix_cols = ["VinaCapital", "Dragon", "Dynam", "Broker desks"]
matrix = [
    dict(theme="Earnings keep growing in 2027", cells={"VinaCapital": dict(s=A, src=[111]), "Dragon": dict(s=A, src=[114]), "Dynam": dict(s=A, src=[116]), "Broker desks": dict(s=A, src=[51])}),
    dict(theme="Ex-Vingroup market is cheap", cells={"VinaCapital": dict(s=A, src=[110]), "Dragon": dict(s=A, src=[114]), "Dynam": dict(s=A, src=[116]), "Broker desks": dict(s=A, src=[51])}),
    dict(theme="FTSE inclusion brings foreign money back", cells={"VinaCapital": dict(s=A, src=[113]), "Dragon": dict(s=A, src=[115]), "Broker desks": dict(s=A, src=[51])}),
    dict(theme="Inflation caps upside", cells={"VinaCapital": dict(s=A, src=[112]), "Dragon": dict(s=S_, src=[114])}),
    dict(theme="Headline index reflects the average stock", cells={"VinaCapital": dict(s=X, src=[110]), "Dragon": dict(s=X, src=[114]), "Dynam": dict(s=X, src=[116])}),
]

catalysts = [
    dict(date="21 Sep 2026", status="live", event="FTSE Emerging inclusion, tranche 1 (10%)", src=[73]),
    dict(date="25 Nov 2026", status="live", event="USTR Section 301 determinations", src=[14]),
    dict(date="27 Nov 2026", status="live", event="Moody's upgrade to Ba1", src=[31]),
    dict(date="Q4 2026", status="watch", event="About VND 93 trn of corporate bonds mature", src=[29]),
    dict(date="28 Dec 2026", status="sched", event="All HNX shares move to HOSE", src=[72]),
    dict(date="22 Mar 2027", status="sched", event="FTSE tranche 2 (20%)", src=[73]),
    dict(date="21 Jun 2027", status="sched", event="FTSE tranche 3 (35%)", src=[73]),
    dict(date="20 Sep 2027", status="sched", event="FTSE tranche 4 (35%)", src=[73]),
    dict(date="2027", status="watch", event="El Niño: up to 4,256 MW power shortfall", src=[117]),
    dict(date="No date", status="watch", event="Central counterparty (CCP) clearing", src=[78]),
]

tiles = [dict(value="−79.9%", slot="tile-dd", src=[1, 2], tone="bad"),
         dict(value="11 yrs", slot="tile-rec", src=[1, 3], tone="bad"),
         dict(value="−18.5%", slot="tile-miss", src=[46, 19], tone="warn"),
         dict(value="30", slot="tile-margin", src=[52], tone="warn")]
pulse = [dict(value="+12.27%", slot="pulse-credit", src=[58, 21]),
         dict(value="113,997bn", slot="pulse-foreign", src=[56]),
         dict(value="10.26x", slot="pulse-pe", src=[33]),
         dict(value="457,460bn", slot="pulse-margin", src=[59])]
rail = [("Credit boom", "loans outrun GDP", "--accent-soft"), ("Margin melt-up", "retail and leverage", "--warn-bg"),
        ("Shock", "policy, fraud, tariffs", "--bad-bg"), ("Forced reset", "cheap again", "--ok-bg")]

data = dict(asof="28 Nov 2026", tiles=tiles, pulse=pulse, episodes=episodes, rail=rail, scoreboard=scoreboard,
            views=views, macro=macro, matrix_cols=matrix_cols, matrix=matrix, catalysts=catalysts)
used = set()


def walk(o):
    if isinstance(o, dict):
        if "src" in o:
            used.update(o["src"])
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)


walk(data)
bad = sorted(i for i in used if i not in passed)
if bad:
    sys.exit(f"cited sources failed url check: {bad}")
# Sources: everything cited in data plus passing sources the copy may cite.
data["sources"] = [{k: v for k, v in s.items() if k != "check"} for i, s in sorted(facts.S.items()) if i in passed]
(H / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(episodes), "episodes,", len(scoreboard), "scoreboard,", len(data["sources"]), "sources; uncited-in-data:",
      len(passed - used))
