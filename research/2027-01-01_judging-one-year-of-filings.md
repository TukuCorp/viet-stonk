# How may one year of filings be judged?

2027-01-01. For the owner to decide. This note is reasoning only: nothing was run and no result was looked at.

**The problem.** VNDirect's filings start in January 2024. Our test years end on 31 December 2024, and 2025-26 is locked for the single G0 run. That leaves one year, and agent #37 was already picked on data that includes it.

**What one year can show.** Suppose a filings rule makes a strategy differ from the original by 5% a year in day-to-day noise. This is the true yearly gain it needs before a test would catch it four times in five, at a 5% false-alarm rate shared over all tries:

| Ideas tried | Gain needed |
|---:|---:|
| 1 | 12 points |
| 5 | 16 points |
| 20 | 18 points |

The test is one-sided: it asks only whether the rule is better, and the 5% is divided equally between the tries. The 5% noise is an example. The needed gain is 2.5, 3.2 and 3.6 times the noise, whatever the noise is. Few real edges are that large, so a one-year backtest will mostly say "can't tell".

## Option A: let the climb use filings on 2024

The proposer writes strategies that read filings, and the judge scores them as usual.

- Can show: that the code works, and that a rule is not a disaster.
- Cannot show: that it adds anything. Filings are empty for 2016-2023, so the other eight years only dilute the answer.
- Tries: one. Each further idea raises the bar above.

## Option B: study price moves after filings, without a strategy

Name the filing types first (for example share issues, insider deals, late accounts). For each, measure the average move against the index over a fixed number of days after the filing is readable.

- Can show: whether prices still move after a type of filing. A type with hundreds of filings gives far more evidence than one yearly return.
- Cannot show: a profit after costs, or that the pattern outlives 2024. Filings cluster on the same days, so the test has to count days, not filings.
- Tries: up to five types, one horizon, all written down before the first look. The 5% false-alarm rate is split between them, so each has to pass at 1%, in the direction written down for it.

## Option C: judge only on days that have not happened yet

Write one rule down now and record it each week beside the paper run, changing nothing in the paper run.

- Can show: the only clean evidence of the three, since nobody can have tuned to it.
- Cannot show: anything soon. After 12 months it has the same one-year limits as the table.
- Tries: one, fixed on the first day.

## Recommendation: B, then C

Use 2024 for the study in B, with at most five types. If one passes, turn it into one rule and record it forward as in C. If none passes, drop filings until there are more years. Do not open the climb to filings (A): it would spend many tries on a year that can support about one.

2025-26 stays locked in every option.

**To decide:** agree to B then C, and name the filing types (five at most) and the number of days to measure. The table below shows what there is to choose from.

## What the 2024 filings are

All 54,687 filings of 2024, sorted by their titles alone. No price was read and no return measured. The type names describe the filing; they say nothing about what prices do. The rules are in `src/vnq/filing_types.py`. To get the same table:

```
vnq filings --since 2024-01-01 --until 2024-12-31 --root <new folder>
vnq filing-types --since 2024-01-01 --until 2024-12-31 --root <new folder>
```

| Type | HOSE | HNX | UPCOM | Other | Total |
|---|---:|---:|---:|---:|---:|
| fund notices | 12,010 | 3 | 2 | 1 | 12,016 |
| financial statements | 198 | 2,620 | 3,858 | 0 | 6,676 |
| board resolution, subject not given or other | 659 | 1,809 | 2,855 | 0 | 5,323 |
| people | 1,575 | 842 | 1,978 | 0 | 4,395 |
| company papers | 1,168 | 644 | 805 | 0 | 2,617 |
| insider or large holder: trade done | 1,438 | 422 | 697 | 0 | 2,557 |
| insider or large holder: trade planned | 1,314 | 413 | 668 | 0 | 2,395 |
| result or audit opinion explained | 1,494 | 171 | 328 | 0 | 1,993 |
| governance report | 464 | 374 | 909 | 0 | 1,747 |
| auditor chosen | 531 | 345 | 748 | 0 | 1,624 |
| trading status or late filing | 473 | 333 | 777 | 0 | 1,583 |
| annual or sustainability report | 420 | 339 | 787 | 0 | 1,546 |
| bonds | 263 | 866 | 14 | 157 | 1,300 |
| large holder's stake | 412 | 290 | 512 | 0 | 1,214 |
| shareholder meeting | 382 | 247 | 500 | 0 | 1,129 |
| listing and registration | 449 | 185 | 245 | 7 | 886 |
| covered warrants | 849 | 8 | 0 | 0 | 857 |
| deals with related parties | 417 | 124 | 152 | 0 | 693 |
| investments and units | 427 | 131 | 86 | 0 | 644 |
| new shares | 404 | 84 | 93 | 0 | 581 |
| dealers' own trading | 0 | 250 | 250 | 0 | 500 |
| foreign ownership | 120 | 164 | 168 | 0 | 452 |
| loans and guarantees | 322 | 75 | 55 | 0 | 452 |
| penalty, tax or court | 171 | 56 | 151 | 0 | 378 |
| share count | 169 | 74 | 56 | 0 | 299 |
| unsorted | 103 | 76 | 105 | 0 | 284 |
| contracts | 132 | 87 | 32 | 0 | 251 |
| business plans and results | 113 | 25 | 24 | 0 | 162 |
| shares bought back | 43 | 14 | 7 | 0 | 64 |
| dividend | 11 | 24 | 0 | 0 | 35 |
| price move explained | 11 | 4 | 11 | 0 | 26 |
| record date | 6 | 0 | 2 | 0 | 8 |
| total | 26,548 | 11,099 | 16,875 | 165 | 54,687 |

"Other" is 164 notices from the securities depository and one from another source.

**How far to trust it.** 284 titles (0.5%) fit no rule. On 100 titles drawn at random and labelled before looking at the rule's answer, 99 agreed. Most titles are standard wording, so 50 more were drawn from those worded only once: 48 agreed. The labels and the rules were both made by Claude, so a second reader could still disagree.

**What to know before choosing:**

- **The feed changes in August 2024.** VNDirect's own group "other disclosure" falls from about 400 filings a month to none in August and September, and stays small after. Penalties and explained price moves nearly stop there, and foreign ownership falls to a quarter. Shareholder meetings have no filing at all in August and September and 16 in October and November. Treat these four types as covering seven months, not twelve.
- **Most board resolutions say nothing.** 4,871 of the 5,323 in that row give only a number or a date. What they decided is in the attachment, which the store does not hold.
- **Dividends are almost absent.** 35 filings in a year, 22 of them in December, and 15 more that mention a dividend but report a new share count. Hundreds of companies pay one each year, so most notices are not in this feed.
- **Some types come in waves.** Accounts, annual reports and governance reports fall in a few weeks, so they give fewer separate days than their count suggests.
- **One filing has one type.** What it is about wins over its form: a board resolution on a loan is under loans. A share issue that pays a dividend is under dividend, but the later notice of the new share count is under share count.

By month:

| Type | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fund notices | 1,159 | 738 | 1,142 | 1,037 | 1,127 | 1,117 | 1,218 | 979 | 841 | 909 | 813 | 936 |
| financial statements | 898 | 319 | 851 | 1,051 | 109 | 39 | 958 | 1,045 | 208 | 976 | 194 | 28 |
| board resolution, subject not given or other | 468 | 317 | 531 | 489 | 459 | 469 | 469 | 438 | 382 | 408 | 374 | 519 |
| people | 291 | 176 | 373 | 658 | 448 | 466 | 420 | 315 | 315 | 360 | 236 | 337 |
| company papers | 201 | 99 | 161 | 203 | 328 | 287 | 289 | 235 | 148 | 192 | 167 | 307 |
| insider or large holder: trade done | 225 | 141 | 234 | 193 | 214 | 266 | 256 | 223 | 199 | 204 | 205 | 197 |
| insider or large holder: trade planned | 241 | 109 | 249 | 185 | 237 | 246 | 197 | 196 | 165 | 208 | 159 | 203 |
| result or audit opinion explained | 255 | 45 | 265 | 458 | 96 | 16 | 250 | 312 | 56 | 222 | 13 | 5 |
| governance report | 1,352 | 181 | 22 | 8 | 2 | 2 | 158 | 3 | 1 | 4 | 8 | 6 |
| auditor chosen | 21 | 13 | 16 | 13 | 141 | 487 | 542 | 104 | 17 | 66 | 111 | 93 |
| trading status or late filing | 54 | 38 | 150 | 532 | 225 | 52 | 201 | 122 | 99 | 75 | 22 | 13 |
| annual or sustainability report | 6 | 52 | 410 | 1,002 | 29 | 23 | 11 | 0 | 0 | 2 | 6 | 5 |
| bonds | 210 | 66 | 73 | 89 | 112 | 54 | 122 | 38 | 30 | 120 | 142 | 244 |
| large holder's stake | 123 | 51 | 108 | 86 | 110 | 119 | 154 | 91 | 51 | 108 | 111 | 102 |
| shareholder meeting | 20 | 14 | 44 | 487 | 208 | 201 | 105 | 0 | 0 | 6 | 10 | 34 |
| listing and registration | 88 | 40 | 41 | 61 | 74 | 84 | 97 | 133 | 67 | 95 | 47 | 59 |
| covered warrants | 70 | 16 | 12 | 44 | 48 | 166 | 71 | 8 | 8 | 31 | 196 | 187 |
| deals with related parties | 148 | 42 | 66 | 41 | 59 | 61 | 40 | 26 | 27 | 34 | 32 | 117 |
| investments and units | 59 | 37 | 57 | 52 | 58 | 68 | 49 | 33 | 39 | 48 | 53 | 91 |
| new shares | 55 | 34 | 43 | 57 | 65 | 61 | 64 | 34 | 39 | 37 | 36 | 56 |
| dealers' own trading | 44 | 32 | 42 | 38 | 44 | 40 | 46 | 44 | 38 | 46 | 42 | 44 |
| foreign ownership | 72 | 47 | 55 | 53 | 60 | 60 | 41 | 19 | 12 | 12 | 15 | 6 |
| loans and guarantees | 40 | 15 | 33 | 26 | 43 | 71 | 54 | 30 | 21 | 32 | 33 | 54 |
| penalty, tax or court | 68 | 40 | 42 | 70 | 57 | 55 | 39 | 1 | 1 | 1 | 2 | 2 |
| share count | 18 | 12 | 12 | 20 | 23 | 35 | 47 | 23 | 27 | 22 | 25 | 35 |
| unsorted | 29 | 17 | 36 | 44 | 38 | 34 | 32 | 14 | 10 | 9 | 6 | 15 |
| contracts | 33 | 15 | 14 | 10 | 36 | 36 | 16 | 6 | 10 | 12 | 9 | 54 |
| business plans and results | 26 | 19 | 25 | 18 | 13 | 1 | 14 | 3 | 7 | 22 | 6 | 8 |
| shares bought back | 9 | 11 | 4 | 5 | 5 | 5 | 8 | 7 | 3 | 3 | 2 | 2 |
| dividend | 0 | 0 | 0 | 0 | 3 | 3 | 6 | 0 | 0 | 1 | 0 | 22 |
| price move explained | 5 | 3 | 7 | 2 | 1 | 4 | 4 | 0 | 0 | 0 | 0 | 0 |
| record date | 1 | 1 | 1 | 0 | 0 | 0 | 2 | 1 | 1 | 0 | 1 | 0 |
| total | 6,289 | 2,740 | 5,119 | 7,032 | 4,472 | 4,628 | 5,980 | 4,483 | 2,822 | 4,265 | 3,076 | 3,781 |
