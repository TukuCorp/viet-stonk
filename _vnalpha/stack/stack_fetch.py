import sys, re, html

import requests


UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept-Language": "vi,en;q=0.8",
}


def clean(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?i)</(p|div|li|tr|h[1-6]|section|article|td|th)>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    raw = re.sub(r"[ \t\xa0]+", " ", raw)
    raw = re.sub(r"\n\s*\n+", "\n", raw)
    return raw.strip()


def main() -> None:
    args = sys.argv[1:]
    insecure = "--insecure" in args
    args = [a for a in args if a != "--insecure"]
    kws = []
    if "--kw" in args:
        i = args.index("--kw")
        kws = [k.strip() for k in args[i + 1].split("|") if k.strip()]
        args = args[:i]
    for url in args:
        print("\n=== ", url)
        try:
            r = requests.get(url, headers=UA, timeout=45, verify=not insecure)
        except Exception as exc:
            print("FAIL", type(exc).__name__, str(exc)[:160])
            continue
        ctype = r.headers.get("content-type", "")
        print("STATUS", r.status_code, ctype, "bytes", len(r.content))
        raw = r.content.decode("utf-8", errors="replace")
        if "json" in ctype.lower():
            import json
            try:
                data = json.loads(raw)
            except Exception:
                print(raw[:200])
                continue
            dump = json.dumps(data, ensure_ascii=False, indent=1)
            for line in dump.splitlines():
                if not kws or any(re.search(k, line, re.I) for k in kws):
                    print(line[:300])
            continue
        txt = clean(raw)
        print("LEN", len(txt))
        shown = 0
        for i, line in enumerate(txt.splitlines()):
            if not kws or any(re.search(k, line, re.I) for k in kws):
                print(f"{i}: {line[:420]}")
                shown += 1
                if shown >= 35:
                    break


if __name__ == "__main__":
    main()
