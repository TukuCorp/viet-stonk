txt = open("_vnstrat/strat-mom/screen_log.txt", encoding="utf-16", errors="replace").read()
for line in txt.splitlines():
    if "CAGR" in line:
        print(line)
