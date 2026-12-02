p = "_vnbeat/build_quant.py"
s = open(p, encoding="utf-8").read()

reps = [
    ("Value in Vietnam means earnings yield, not book. Two independent passes over the same panel produce a 5.78% a year EP factor with t=1.75, an EP coefficient that beats book-to-market in a Fama-MacBeth horse race (t=2.08 against -0.23), and a VN-3 model built on EP that outperforms the Fama-French three-factor model. The book-to-market version is not significant on its own.",
     "Value in Vietnam means earnings yield, not book. The same 2008-2022 panel, tested three ways, gives a 5.78% a year EP factor with t=1.75, an EP coefficient that beats book-to-market in a Fama-MacBeth horse race (t=2.08 against -0.23), and a VN-3 model built on EP that outperforms the Fama-French three-factor model. The book-to-market version is not significant on its own."),
    ("The published evidence is an idiosyncratic-volatility spread at t=-1.74 on HOSE and an Asian multi-market BAB paper that does not include Vietnam. The low-vol score of 15 rests on the IVol result plus the external BAB literature, and should be treated as weaker than its rank suggests.",
     "The direct evidence is an idiosyncratic-volatility spread at t=-1.74 on HOSE; the BAB work I found covers five large Asian markets and reports no Vietnam result. The low-vol score of 15 therefore rests on the IVol spread plus the external BAB literature, and should be treated as weaker than its rank suggests."),
]

miss = []
for a, b in reps:
    if a in s:
        s = s.replace(a, b)
    else:
        miss.append(a[:60])
print("misses", miss)
open(p, "w", encoding="utf-8", newline=chr(10)).write(s)
