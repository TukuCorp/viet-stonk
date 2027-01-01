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

**To decide:** agree to B then C, and name the filing types (five at most) and the number of days to measure.
