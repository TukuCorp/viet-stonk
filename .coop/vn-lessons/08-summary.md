# 08 Summary: Vietnam Market Memory

Published: https://claude.ai/artifact/UYwUeQb9LZz9ndRGCcRr5h (private)
Source: `.lavish/2026-11-28-vietnam-lessons.html`, built by `_vnlessons/build_data.py` + `build_lessons.py`

## What was done
- Three necro lanes (houses, brokers, credit; deepseek-v4.1-flash) produced 55 + 55 + 38 rows.
- 87 sources needle-checked on fetched pages; 78 pass; 55 cited on the page. The 9 failures were dropped.
- Page: 3 acts (Lessons 7, Insights 6, Foresights 6), 5 charts + cycle SVG, broker scorecard (16 targets 2022-25), house agreement matrix, catalyst calendar, 19-rule filterable rulebook.
- Copy: Claude fact-first draft, agy rewrite (unslop), fact_guard "no fact drift".

## Proof
- `python -X utf8 _vnlessons/build_lessons.py` -> `wrote ... 63714 bytes; 19 rules; 55 sources cited; scoreboard True`
- `shot.py --artifact` -> phone 393 OK, phone-landscape 852 OK, desktop 1440 OK
- agy verify r2: PASS (20/20 claims traced, recomputations within tolerance)

## Scores
| Round | Peer verdict | Peer score | Claude score |
|---|---|---|---|
| critique r1 | APPROVE | no score | - |
| review r1 | CHANGES (4 should, 3 nit) | - | - |
| verify r1 | ISSUES | 8/10 | - |
| verify r2 | PASS | 9/10 | 8/10 |

## Disputes / declined
- R5 curly quotes, R6 rail wording, R7 fragment without doctype: declined (valid HTML; artifact publish wraps it).
- Review and verify r1 combined into one handoff because Claude quota was at 24%.

## Unverified or judgment calls
- 2025 drawdown uses Vietcap's stated -17% (3-9 Apr); the pre-shock level is implied.
- 2007 peak date: Baochinhphu says 12/2/2007, CafeF 12/3/2007; page uses 12 Mar (CafeF).
- CCP launch has no fetchable dated source; shown undated.
- Lesson "credit > GDP by 10pp precedes busts" is a pattern read from FiinRatings data, not a source's claim.
- Broker range targets plotted at midpoint.
