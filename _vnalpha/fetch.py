import sys, re, html, urllib.request, urllib.error

sys.stdout.reconfigure(encoding="utf-8")

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def clean(raw):
    raw = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?is)<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?is)</(p|div|li|h[1-6]|tr|td)>\s*", "\n", raw)
    txt = re.sub(r"(?s)<[^>]+>", " ", raw)
    txt = html.unescape(txt)
    txt = re.sub(r"[ \t\xa0]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    return txt.strip()


def get(url):
    try:
        import requests
        r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "vi,en;q=0.8"}, timeout=45)
        r.raise_for_status()
        if not r.encoding:
            r.encoding = "utf-8"
        return r.text
    except ImportError:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "vi,en;q=0.8"})
        with urllib.request.urlopen(req, timeout=45) as r:
            data = r.read()
            enc = r.headers.get_content_charset() or "utf-8"
        try:
            return data.decode(enc, "replace")
        except LookupError:
            return data.decode("utf-8", "replace")


def main():
    args = sys.argv[1:]
    kws = []
    if "--kw" in args:
        i = args.index("--kw")
        kws = [k.strip() for k in args[i + 1].split("|") if k.strip()]
        args = args[:i]
    for url in args:
        print("\n=== ", url)
        try:
            raw = get(url)
        except Exception as e:
            print("FETCH-FAIL", type(e).__name__, str(e)[:160])
            continue
        t = re.search(r"(?is)<title[^>]*>(.*?)</title>", raw)
        title = html.unescape(re.sub(r"\s+", " ", t.group(1))).strip() if t else ""
        print("TITLE:", title[:220])
        dates = re.findall(r"\b\d{1,2}[/.-]\d{1,2}[/.-]20\d{2}\b|\b20\d{2}-\d{2}-\d{2}\b", clean(raw)[:9000])
        print("DATES:", ", ".join(dict.fromkeys(dates))[:200])
        body = clean(raw)
        print("LEN:", len(body))
        if not kws:
            print("HEAD:", re.sub(r"\s+", " ", body[:700]))
        for kw in kws:
            hits = 0
            for m in re.finditer(re.escape(kw), body, re.I):
                s = max(0, m.start() - 260)
                print("  [", kw, "] ...", re.sub(r"\s+", " ", body[s:m.end() + 340]))
                hits += 1
                if hits >= 2:
                    break


main()
