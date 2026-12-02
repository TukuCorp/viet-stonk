import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

checks = [
    ("DNSE BGE audit", "https://www.dnse.com.vn/senses/tin-tuc/tu-lai-394-ty-dong-thanh-lo-766-ty-dong-khi-bao-cao-kiem-toan-co-the-bien-ky-vong-thanh-cu-soc-tren-san-35206286", ["394", "766", "BGE"]),
    ("VnFinance MWG", "https://vnfinance.vn/co-phieu-mwg-tiep-tuc-but-pha-dua-von-hoa-the-gioi-di-dong-vuot-moc-115000-ty-dong-69626.html", ["MWG", "78", "115"]),
    ("BaoChinhPhu FTSE", "https://baochinhphu.vn/chung-khoan-viet-nam-chinh-thuc-gia-nhap-ro-chi-so-toan-cau-ftse-russell-102260918194839151.htm", ["FTSE", "21"]),
    ("FiinPro Pricing", "https://www.fiinpro.com.vn/Pricing", ["9", "FiinPro"]),
    ("WiData MCP", "https://wigroup.vn/san-pham/widatamcp", ["MCP", "WiData"]),
    ("TuoiTre HNX->HOSE", "https://tuoitre.vn/toan-bo-co-phieu-tren-hnx-se-chuyen-sang-hose-tu-ngay-28-12-so-luu-y-nha-dau-tu-100261123182145525.htm", ["28", "HOSE", "HNX"]),
]

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
for name, url, needles in checks:
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            found = [n for n in needles if n.lower() in body.lower()]
            print(f"OK {resp.status} | {name} | matched {len(found)}/{len(needles)} ({found})")
    except Exception as e:
        print(f"ERR | {name} | {type(e).__name__}: {e}")
