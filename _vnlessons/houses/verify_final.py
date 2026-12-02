import sys, re
sys.stdout.reconfigure(encoding="utf-8")
t = open("vnlessons-houses.md", encoding="utf-8").read()
print("pre2015 fix:", "annual reports before 2015" in t)
print("thirty sources:", "The thirty sources listed" in t)
print("tenders fix:", "programme of three 10% tenders" in t)
print("NOT FOUND rows:", t.count("| NOT FOUND |"))
print("rows A/B/C:", len(re.findall(r"(?m)^\| A\d", t)), len(re.findall(r"(?m)^\| B\d", t)), len(re.findall(r"(?m)^\| C\d", t)))
print("total table rows:", len(re.findall(r"(?m)^\| [ABC]\d", t)))
