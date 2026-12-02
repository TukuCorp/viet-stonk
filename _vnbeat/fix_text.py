p = "_vnbeat/build_quant.py"
s = open(p, encoding="utf-8").read()
reps = [
    ("Foreign investor net flow (khoi ngoai)", "Foreign investor net flow (khối ngoại)"),
    ("Insider pre-trade disclosure (giao dich noi bo)", "Insider pre-trade disclosure (giao dịch nội bộ)"),
    ("Insider pre-trade disclosure (giao dich noi bo)", "Insider pre-trade disclosure (giao dịch nội bộ)"),
    ("Proprietary desk flow (tu doanh)", "Proprietary desk flow (tự doanh)"),
    ("Limit-hit continuation (tran/san)", "Limit-hit continuation (trần/sàn)"),
    ("No peer-reviewed or broker study quantifying the predictive value of tu doanh net flow", "No peer-reviewed or broker study quantifying the predictive value of tự doanh net flow"),
    ("Giao dich cua nha dau tu to chuc va tinh thong tin cua gia co phieu", "Giao dịch của nhà đầu tư tổ chức và tính thông tin của giá cổ phiếu"),
    ("Tu doanh cong ty chung khoan: how proprietary flow", "Tự doanh công ty chứng khoán: how proprietary flow"),
]
for a, b in reps:
    if a in s:
        s = s.replace(a, b)
    else:
        print("MISS:", a[:50])
open(p, "w", encoding="utf-8", newline=chr(10)).write(s)
print("done", len(s))
