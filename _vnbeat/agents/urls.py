import sys, re, requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}


def main():
    sm = sys.argv[1]
    pat = re.compile(sys.argv[2] if len(sys.argv) > 2 else ".", re.I)
    r = requests.get(sm, headers=UA, timeout=40)
    r.encoding = "utf-8"
    locs = re.findall(r"<loc>([^<]+)</loc>", r.text) or re.findall(r"https?://\S+", r.text)
    seen = []
    for u in locs:
        if pat.search(u) and u not in seen:
            seen.append(u)
    print(f"SITEMAP {sm} status={r.status_code} total={len(locs)} matched={len(seen)}")
    for u in seen:
        print(u)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
