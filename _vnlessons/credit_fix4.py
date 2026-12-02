import sys

p = "vnlessons-credit.md"
t = open(p, encoding="utf-8").read()


def rep(a, b):
    global t
    if a not in t:
        print("MISSING:", a[:90])
        sys.exit(1)
    t = t.replace(a, b, 1)


pairs = [
    ("| B2007 | 2007 | 6.5 | 12.63 |", "| B2007 | 2007 | 6.5 | 8.30 |"),
    ("| B2008 | 2008 | 9.5 | 19.89 |", "| B2008 | 2008 | 9.5 | 22.97 |"),
    ("| B2009 | 2009 | 7.0 | 6.52 |", "| B2009 | 2009 | 7.0 | 6.88 |"),
    ("| B2010 | 2010 | 7.0 | 11.75 |", "| B2010 | 2010 | 7.0 | 9.19 |"),
    ("| B2011 | 2011 | 15.0 | 18.13 |", "| B2011 | 2011 | 15.0 | 18.58 |"),
    ("| B2012 | 2012 | 9.0 | 6.81 |", "| B2012 | 2012 | 9.0 | 9.21 |"),
    ("| B2013 | 2013 | 7.0 | 6.04 |", "| B2013 | 2013 | 7.0 | 6.60 |"),
    ("| B2014 | 2014 | 6.5 | 1.84 |", "| B2014 | 2014 | 6.5 | 4.09 |"),
    ("2007,6.5,12.63,", "2007,6.5,8.30,"),
    ("2008,9.5,19.89,", "2008,9.5,22.97,"),
    ("2009,7.0,6.52,", "2009,7.0,6.88,"),
    ("2010,7.0,11.75,", "2010,7.0,9.19,"),
    ("2011,15.0,18.13,", "2011,15.0,18.58,"),
    ("2012,9.0,6.81,", "2012,9.0,9.21,"),
    ("2013,7.0,6.04,", "2013,7.0,6.60,"),
    ("2014,6.5,1.84,", "2014,6.5,4.09,"),
]
for a, b in pairs:
    rep(a, b)

rep("CPI 18.13%, refinancing rate 15%", "CPI averaged 18.58%, refinancing rate 15%")
rep("CPI reached 18.13% and the refinancing rate 15%", "CPI averaged 18.58% and the refinancing rate 15%")
rep("GDP is real growth (%).", "GDP is real growth (%); the 2011-2025 vintage is the one in S1, and later revisions differ by up to 0.4 pp.")
open(p, "w", encoding="utf-8").write(t)
print("ok", len(t))
