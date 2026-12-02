# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, pt

sys.stdout.reconfigure(encoding="utf-8")
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")


def txt(name, layout=False):
    p = os.path.join(C, name)
    t = pt.text(p) if layout else lib.pdf_text(p)
    return " ".join(t.split())


checks = [
    ("4a605a696699e345.pdf", ["2,308.1", "6.3", "5.0", "27"]),
    ("2a11928b0bdb8253.pdf", ["1,574.7", "9.2", "5.5", "29"]),
    ("vmeef_202610.pdf", ["1,997.5", "14.4"]),
    ("dcds_202610.pdf", ["5.710,5", "64,8", "17,8", "57,6", "58,0"]),
    ("0bbf7da826c85d25.pdf", ["832,1", "30,3", "-4,3", "8,4", "49,0"]),
    ("646d9366a9ef55db.pdf", ["1.33bn", "42.5", "-10.2", "1.50%", "-12.70%"]),
    ("vcbf_202610.pdf", ["1,578", "842", "16.45", "5.64", "11.15"]),
    ("429519d9bccf79d0.pdf", ["1,245.2", "-11.31%", "40,543.79"]),
    ("be274ef9fe3cc65a.pdf", ["784.25", "-14.68", "-17.32", "490.23", "643.79"]),
    ("kim_202609.pdf", ["47.4", "28.9", "-7.4", "2.0%"]),
    ("e90fea93f9153cce.pdf", ["11.74", "2.50%", "7.44", "44.69"]),
]

bad = 0
for name, needles in checks:
    body = txt(name, layout=(name == "kim_202609.pdf"))
    for n in needles:
        if n not in body:
            bad += 1
            print("MISSING", name, repr(n))
    print(("ok   " if all(n in body for n in needles) else "FAIL "), name, len(body))
print("failures:", bad)
