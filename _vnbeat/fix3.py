p = "_vnbeat/build_quant.py"
s = open(p, encoding="utf-8").read()

reps = [
    ("Thirty scripted searches in English and Vietnamese, run between 14:00 and 14:20 UTC on 29 November 2026 (21:00-21:20 UTC+7)",
     "Thirty-six scripted queries in English and Vietnamese, run between 14:00 and 14:20 UTC on 29 November 2026 (21:00-21:20 UTC+7), at the top of the 35-query budget"),
    ("the few papers that mention them (Truong et al. 2007) conclude that retail commission consumes short-horizon momentum profits",
     "the one paper that models them for Vietnam (Truong et al. 2007) concludes that retail commission can wipe out short-horizon momentum profits while institutional cost levels may preserve them"),
    ("Near-minus-far 52-week high 0.33%/wk, t=2.49 after size control; the strongest anomaly that the VN-4 does not fully absorb",
     "Near-minus-far 52-week high 0.33%/wk, t=2.49 after size control; the largest non-turnover anomaly in the CAPM sorts, though the VN-4 absorbs it"),
]

miss = []
for a, b in reps:
    if a in s:
        s = s.replace(a, b)
    else:
        miss.append(a[:60])
print("misses", miss)
open(p, "w", encoding="utf-8", newline=chr(10)).write(s)
