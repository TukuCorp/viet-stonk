import json
from pathlib import Path

files = sorted(Path("data/raw/vndirect").glob("*.json"))
print("vndirect raw json count:", len(files))
if files:
    d = json.loads(files[0].read_text(encoding="utf-8"))
    rows = d.get("data", []) if isinstance(d, dict) else d
    print("sample file:", files[0].name, "rows:", len(rows))
    if rows:
        print("keys:", sorted(rows[0].keys()))
        print("sample row:", {k: rows[0].get(k) for k in ("code", "date", "close", "adClose", "basicPrice", "change", "pctChange")})
