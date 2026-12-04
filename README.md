# viet-stonk

Vietnam stock market research workspace covering catalysts, market microstructure, funds and ETFs, quantitative strategies, and brokerage or credit lessons.

## Research tracks

```mermaid
flowchart TD
    Root["viet-stonk"]
    Alpha["vnalpha (catalysts, microstructure, stack)"]
    Beat["vnbeat (agents, domestic/offshore ETFs, funds, quant)"]
    Lessons["vnlessons (brokers, credit, houses)"]

    Root --> Alpha
    Root --> Beat
    Root --> Lessons
```

| Track | Briefs | Reports | Working folder |
|---|---|---|---|
| `vnalpha` | `vnalpha-brief-vn-catalysts.md`, `vnalpha-brief-vn-micro.md`, `vnalpha-brief-vn-stack.md` | `vnalpha-vn-catalysts.md`, `vnalpha-vn-micro.md`, `vnalpha-vn-stack.md` | `_vnalpha/` |
| `vnbeat` | `vnbeat-brief-agents.md`, `vnbeat-brief-etf-dom.md`, `vnbeat-brief-etf-off.md`, `vnbeat-brief-funds.md`, `vnbeat-brief-quant.md` | `vnbeat-agents.md`, `vnbeat-etf-dom.md`, `vnbeat-etf-off.md`, `vnbeat-funds.md`, `vnbeat-quant.md` | `_vnbeat/` |
| `vnlessons` | `vnlessons-brief-brokers.md`, `vnlessons-brief-credit.md`, `vnlessons-brief-houses.md` | `vnlessons-brokers.md`, `vnlessons-credit.md`, `vnlessons-houses.md` | `_vnlessons/` |

## Workflow

Each research question starts as a `*-brief-*.md` prompt file and produces a matching report markdown file plus supporting artifacts inside `_vnalpha/`, `_vnbeat/`, or `_vnlessons/`. HTML reviews and agent scratchpads live under `.lavish/` and `.coop/`.

## Disclaimer

This repository contains personal market research notes and scripts for study only. Nothing here is investment advice.
