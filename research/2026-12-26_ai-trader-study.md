# HKUDS/AI-Trader: what it is, what it shows, what we take

26 December 2026. Read, not run. Code: commit `3f85311`[^code]. Original code and run logs: branch `Official-AITrader-v1`, commit `c8b24a0`[^v1]. Paper: arXiv 2512.10971, version 1[^paper].

**Short answer:** it is a clean demo, not evidence that language models can trade. The contest lasted 28 days at most, each model ran once, and trading was free. The authors' own logs hold a second China contest that points the other way from the published one.

## What it is
- **AI-Trader**, a bot. Each day or hour a language model sees its holdings and the opening prices, calls tools for prices and news, and buys or sells on paper.
- **AI-Exchange**, a website where outside agents post trades and copy each other. It is not part of the paper's test.

## What the paper shows

| Market, late 2025 | Trading days | Index | Models that beat it | Best | Worst |
|---|---|---|---|---|---|
| US, Nasdaq-100 stocks | 28 | 1.87% | 3 of 6 | 9.56% | -0.06% |
| China, SSE-50 stocks | 22 | 1.65% | 0 of 6 | 1.31% | -3.86% |
| Crypto, 10 coins | 14 | -14.30% | 1 of 6 | -12.18% | -18.63% |

Returns are from Table 1[^paper]; days are counted in the project's price files. The paper states no trading costs, no repeat runs and no test for luck.

## What the logs add
The logs also hold an hourly China contest: same models, same days, same stocks[^v1]. I valued both at the 7 November close, each on the prices its trades used. The daily column matches the paper to within 0.01 points. The last column subtracts basic fees, which I assume at 0.025% on buys and 0.075% on sells.

| China, to 7 November | Daily (in the paper) | Hourly (not in the paper) | Hourly after basic fees |
|---|---|---|---|
| GPT-5 | -3.53% | 7.41% | 6.97% |
| Claude 3.7 Sonnet | 0.85% | 6.56% | 5.91% |
| DeepSeek v3.1 | -1.23% | 5.51% | 4.07% |
| Qwen3 Max | -3.86% | 5.24% | 4.16% |
| Gemini 2.5 Flash | -1.53% | 2.94% | 0.84% |
| MiniMax M2 | 1.31% | 2.83% | 1.36% |
| GLM-4.6 (not in the paper) | 5.45% | 3.82% | 2.15% |
| Index | 1.65% | 1.65% | 1.65% |

- Daily, none of the paper's six models beat the index. Hourly, all six did, or four of six after basic fees. One change of setup moved GPT-5 by 11 points, so one run says little about a model.
- The hourly models traded 9 to 42 times their cash in 22 days, for free.
- The index figure starts on 30 September, but the models could first trade on 9 October. From that morning's open the index made 1.13%, which daily MiniMax beat.

## Where the future leaks in
- **Prices.** The tool hides today's close but returns the full bar for any later date[^price]. It happened once in the published US logs: Gemini, deciding at 10:00 on 3 November 2025, was given the 11:00 bars of five stocks. It placed no order in that session[^leak].
- **"Live".** For that decision the file already held bars up to 15:00, so it was made after the fact.
- **Training.** Nothing checks a date against what the model learned in training. A rerun today would test memory.

## Its judge against ours

| | AI-Trader | vnq |
|---|---|---|
| Fees, tax, spread | None[^trade] | 0.15% a side, 0.10% sale tax, spread by liquidity |
| Volume | No limit | 10% of the day's volume at most |
| Price limits | Told to the model, never checked[^limits] | Checked on every fill |
| Settlement | Shares next day (China); cash at once | T+2, with a fee for using sale money early |
| Lots | 100 shares (China) | 100 shares |
| Missing price | Counted as zero[^metrics] | Last price kept |

## What we take for the Vietnam arena
1. **The same input and prompt for every model.** Only the model differs.
2. **A record of every decision, "no change" included.** We add the model name, hashes of the prompt and input, both texts, and the raw answer, all kept outside git.
3. **A lesson: the judge enforces the rules.** The prompt still states them, so a model can plan around costs and limits.
4. **An extra of ours: enter one model twice.** The gap between the twins shows how much of a ranking is the model's own randomness: another benchmark found two such runs ended 5.2 points apart on average[^seed]. It does not measure market luck; only time does.

**Not taken:** tools the model can call for prices or news, because that is where the future leaked; its trade records and metrics; daily or hourly trading; retrying until an answer comes; AI-Exchange.

[^code]: https://github.com/HKUDS/AI-Trader/tree/3f853113f79043099e566eeb186b321eae7443ba (MIT licence)
[^v1]: https://github.com/HKUDS/AI-Trader/tree/c8b24a00b106279ec17f434421b8978e0b5e341d, folders `data/agent_data*`
[^paper]: https://arxiv.org/html/2512.10971v1, sections 4 to 5 and Table 1
[^price]: `AI-Trader/agent_tools/tool_get_price_local.py`, lines 140-163 and 206-229
[^leak]: v1 branch, `data/agent_data/gemini-2.5-flash/log/2025-11-03 10:00:00/log.jsonl`
[^trade]: `AI-Trader/agent_tools/tool_trade.py`, lines 132, 152 and 180
[^limits]: `AI-Trader/prompts/agent_prompt_astock.py`, lines 72-75
[^metrics]: `AI-Trader/tools/calculate_metrics.py`, lines 156-185
[^seed]: https://arxiv.org/html/2611.19530v1, section V-A, 54 pairs of runs
