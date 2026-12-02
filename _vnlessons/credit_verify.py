import re

t = open("vnlessons-credit.md", encoding="utf-8").read()
L = t.split(chr(10))
print("chars", len(t), "lines", len(L))
for tag, n in [("A", 12), ("B", 13), ("C", 8), ("D", 7), ("E", 8)]:
    rows = [l for l in L if re.match(r"\| " + tag + r"[0-9]", l)]
    bad = [(l[:12], l.count("|")) for l in rows if l.count("|") != n]
    print(tag, len(rows), "bad", bad)
print("A-C total", sum(1 for l in L if re.match(r"\| [ABC][0-9]", l)))
print("csv", t.count("~~~csv"))
print("dollar", t.count(chr(36)), "backtick", t.count(chr(96)))
print("18.13", t.count("18.13"))
refs = set(re.findall(r"\[S([0-9]+)\]", t))
print("cited", len(refs), "missing", [x for x in refs if ("S" + x + " -") not in t])
badrows = [l[:14] for l in L if re.match(r"\| [ACDE][0-9]", l) and "VERIFIED" in l and "http" not in l]
print("verified no url", badrows)
sec = t.split("## 3. LESSONS")[1].split("## 4. INSIGHTS")[0]
ins = t.split("## 4. INSIGHTS")[1].split("## 5. FORESIGHTS")[0]
fore = t.split("## 5. FORESIGHTS")[1].split("## 6.")[0]
print("lessons", sec.count("- "), "rules", sec.count("Rule:"))
print("insights", ins.count("- "))
print("foresights", fore.count("- "), "falsifiers", fore.count("prove it wrong"))
