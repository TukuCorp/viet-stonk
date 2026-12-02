p = "_vnbeat/build_quant.py"
s = open(p, encoding="utf-8").read()

reps = [
    # time
    ("Thirty scripted searches in English and Vietnamese, run between 14:00 and 15:10 UTC+7 on 29 November 2026",
     "Thirty scripted searches in English and Vietnamese, run between 14:00 and 14:20 UTC on 29 November 2026 (21:00-21:20 UTC+7)"),
    # authors, table rows
    ("HOSE 2006-2015 daily flow and returns: foreign investors are positive feedback traders, and the paper reports timing ability in their trading (IRFA 52:88-93). A 2026 Review of Financial Economics study finds the same lagged momentum behaviour in foreign portfolio investment",
     "Vo (2017), IRFA 52:88-93, HOSE 2006-2015 daily data: foreign investors are positive feedback traders and the paper reports timing ability. Tran et al. (2026) find the same lagged momentum behaviour in foreign portfolio investment"),
    ("HOSE 2020-2025: treated stocks underperform matched controls by about 5 percentage points over the next 30 trading days, with no mean reversion and only a mild pre-announcement drift (J. Economics and Finance 50(1))",
     "Nguyen, Ha, Vo & Ngo (2026), J. Economics and Finance 50(1), HOSE 2020-2025: treated stocks underperform matched controls by about 5 percentage points over the next 30 trading days, with no mean reversion and only a mild pre-announcement drift"),
    ("Pre-trade announcements carry large significant abnormal returns; purchase requests +1.50% and sale requests -2.39% over the following 30 trading days, both at 1% (VN30 sample, EFMA 2017). Trade completions add no significant return, and the 2023 IRLE study shows outsiders trade the request and absorb the post-trade effect. Executive sales in mid and large caps reach -6.21% and -4.49%",
     "Lefebvre & Nguyen (2017), EFMA working paper, VN30 sample: purchase requests +1.50% and sale requests -2.39% over the following 30 trading days, both at 1%. Lefebvre & Mazza (2023), IRLE: completions add no significant return, and outsiders trade the request, absorbing the post-trade effect. Executive sales in mid and large caps reach -6.21% and -4.49%"),
    ("Completion announcements deliver no significant abnormal return over 30 days (IRLE 2023); cancellations average about zero (EFMA 2017)",
     "Lefebvre & Mazza (2023), IRLE: no significant abnormal return over 30 days after completion. Lefebvre & Nguyen (2017): cancellations average about zero"),
    ("592 firms, 4,495 observations on HOSE/HNX: institutional trading raises price informativeness and institutional buys precede positive abnormal returns (Vietnamese journal, 2025)",
     "Vietnamese journal article (2025), 592 firms and 4,495 observations on HOSE/HNX: institutional trading raises price informativeness and institutional buys precede positive abnormal returns"),
    ("2019-2024 daily VN30F1M, F2M, F1Q, F2Q: cost-of-carry cointegration holds and the front month leads the VN30 index; high retail participation amplifies spot volatility in speculative periods (JEBS, 2025)",
     "Tran & Le (2025), JEBS, 2019-2024 daily VN30F1M, F2M, F1Q and F2Q: cost-of-carry cointegration holds and the front month leads the VN30 index; high retail participation amplifies spot volatility in speculative periods"),
    ("1,962 dividend events from 432 listed firms, 2008-2015: abnormal returns around both the announcement and the ex-date. A 2024 study of bank stocks finds abnormal returns on the ex-date that persist to the third day. A 2010-2023 HOSE+HNX study finds positive cumulative abnormal returns for every dividend form, strongest for first-time payers",
     "Dinh & Nguyen (2016), IJEF 8(7):207, 1,962 events from 432 firms over 2008-2015, abnormal returns around both the announcement and the ex-date. Phung & Dao (2024) find bank-stock abnormal returns on the ex-date that persist to the third day. A 2010-2023 HOSE+HNX study in the same search set finds positive cumulative abnormal returns for every dividend form, strongest for first-time payers"),
    ("Vietnam data: a negative relationship between the sentiment indicator and stock returns (QREF 87:367-376)",
     "Phan, Bertrand, Phan & Vo (2023), QREF 87:367-376, Vietnam data: a negative relationship between the sentiment indicator and stock returns"),
    # table 1 liquidity author
    ('"Huang, Liu & Shu (2023); Vo (2018), Economic Papers 37 for the liquidity 4-factor model"',
     '"Huang, Liu & Shu (2023); Hoang & Phan (2018), Economic Papers 37 for the liquidity 4-factor model"'),
    ("Vo: market+size+value+liquidity is the best-fitting model for Vietnam",
     "Hoang & Phan: market+size+value+liquidity is the best-fitting model for Vietnam"),
    ('"2008-2022; Vo sample 2007-2015"', '"2008-2022; Hoang-Phan sample 2007-2015"'),
    # sources
    ("Vo X. V. (2018). Is Liquidity Priced in the Vietnamese Stock Market? Economic Papers 37. Abstract read.",
     "Hoang L. T. and Phan T. T. (2018). Is Liquidity Priced in the Vietnamese Stock Market? Economic Papers 37. Abstract read."),
    ("Nguyen T. et al. (2021). The size effect and default risk: Evidence from the Vietnamese stock market. Review of Financial Economics. Abstract read.",
     "Le Q. D. and Bertrand P. (2021). The size effect and default risk: Evidence from the Vietnamese stock market. Review of Financial Economics. Abstract read."),
    ("Nguyen T. T. et al. (2017). Trading of foreign investors and stock returns in an emerging market - Evidence from Vietnam. International Review of Financial Analysis 52:88-93. Abstract read.",
     "Vo X. V. (2017). Trading of foreign investors and stock returns in an emerging market - Evidence from Vietnam. International Review of Financial Analysis 52:88-93. Abstract read."),
    ("Nguyen P. T. (2026). Impact of margin cuts on stock returns and trading value: evidence from the Vietnamese stock market. Journal of Economics and Finance 50(1). Abstract read.",
     "Nguyen L. G. B., Ha Q. H., Vo P. A. K. and Ngo T. P. (2026). Impact of margin cuts on stock returns and trading value: evidence from the Vietnamese stock market. Journal of Economics and Finance 50(1). Abstract read."),
    ("Lefebvre and Nguyen (2017). Insider Trading in Vietnam. EFMA 2017 Athens working paper. Full text read.",
     "Lefebvre J. and Nguyen (2017). Insider Trading in Vietnam. EFMA 2017 Athens working paper. Full text read."),
    ("Author(s) of IRLE paper (2023). Advance disclosure of insider transactions: Empirical evidence from the Vietnamese stock market. International Review of Law and Economics. Abstract and highlights read.",
     "Lefebvre J. and Mazza P. (2023). Advance disclosure of insider transactions: Empirical evidence from the Vietnamese stock market. International Review of Law and Economics. Abstract and highlights read."),
    ("Dinh N. and Nguyen C. C. (2015). Dividend Announcement and Ex-Dividend Effects on Stock Return. International Journal of Economics and Finance 8(7):207. Abstract read.",
     "Dinh B. N. and Nguyen C. C. (2016). Dividend Announcement and Ex-Dividend Effects on Stock Return. International Journal of Economics and Finance 8(7):207. Abstract read."),
]

miss = []
for a, b in reps:
    if a in s:
        s = s.replace(a, b)
    else:
        miss.append(a[:60])

print("misses", miss)
open(p, "w", encoding="utf-8", newline=chr(10)).write(s)
print("ok", len(s))
