import re
t = open("vnbeat-quant.md", encoding="utf-8").read()
urls = sorted(set(re.findall(r"https?://[^\s|)]+", t)))
print("unique urls", len(urls))
for u in urls:
    print(len(u), u)
