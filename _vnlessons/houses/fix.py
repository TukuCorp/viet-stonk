import sys
sys.stdout.reconfigure(encoding="utf-8")
p = "vnlessons-houses.md"
t = open(p, encoding="utf-8").read()

a = "VEIL's pre-2016 annual reports are not on the public CDN, so Dragon's 2008 and 2011 statements come from its 2012 AGM circular and its 2015 annual report rather than a 2008 letter."
b = "VEIL's annual reports before 2015 are not on the public CDN, so Dragon's 2011-12 record comes from its 2012 AGM circular and its 2015 annual report rather than contemporaneous letters, and no 2008 document was located."
t = t.replace(a, b)

a2 = "Third"

open(p, "w", encoding="utf-8").write(t)
print(len(t), "chars")
print("changed", a not in t, c not in t)
