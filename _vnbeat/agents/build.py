import sys, os

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "..", "..", "vnbeat-agents.md")

parts = []
for name in ("frag1.md", "frag2.md", "frag3.md"):
    with open(os.path.join(BASE, name), encoding="utf-8") as f:
        parts.append(f.read().strip("\n"))

doc = "\n\n".join(parts) + "\n"

fixes = [
    ("| 6 | **InvestorBench**",
     "| 6 | **InvestorBench** (ACL 2025 long paper; arXiv 2412.18174) | Single agent with profile, layered memory, planning and tool modules; benchmark harness across many backbone LLMs. | Seven US stocks, crypto and an ETF; windows vary by task. | Proprietary-model average CR 12.1% and SR 0.445 across the seven stocks; GPT-4 CR 2.81%, SR 0.110; Qwen2.5-72B CR 4.51%, SR 0.227. No buy-and-hold column in Table 2. | No. | Single-agent; scores are per-stock, not multi-asset portfolios; no cost model; wide dispersion across backbones. | 2 | VERIFIED | https://aclanthology.org/2025.acl-long.126.pdf |"),
    ("| 7 | **AI-Trader**",
     "| 7 | **AI-Trader** (arXiv 2512.10971) | Minimal-information autonomous agents that must search, verify and synthesise live market information with tools. | Live: US stocks, A-shares, crypto, 2-5 week windows. | US market GPT-5 CR 1.56% vs QQQ 1.87%; Qwen3-Max 0.39%; A-share GPT-5 -3.53% and Qwen3-Max -3.86%; most agents show poor returns and weak risk control. | Not reported. | Very short windows; live noise; not reproducible; results dominated by market moves. | 3 | VERIFIED | https://arxiv.org/html/2512.10971v1 |"),
]

lines = doc.split("\n")
for prefix, newline in fixes:
    for i, l in enumerate(lines):
        if l.startswith(prefix):
            lines[i] = newline
            break
doc = "\n".join(lines)
doc = doc.replace("| 3 | PARTIAL | https://arxiv.org/html/2508.11152v1 |",
                  "| 3 | VERIFIED (qualitative) | https://arxiv.org/html/2508.11152v1 |")
doc = doc.replace("InvestorBench,2024,NA,NA,no,2", "InvestorBench,2024,0.445,NA,no,2")
for a, b in [
    ("Reported figures are the papers own.", "Reported figures are the papers' own."),
    ("VPBankS NEO API documentation", "VPBankS's NEO API documentation"),
    ("the portal own search summary", "the portal's own search summary"),
    ("SSI futures ladder and TCBS futures fees", "SSI's futures ladder and TCBS's futures fees"),
    ("DNSE 2026 progressive futures ladder", "DNSE's 2026 progressive futures ladder"),
    ("the benchmark own framing", "the benchmark's own framing"),
    ("SSI futures fee schedule", "SSI's futures fee schedule"),
    ("arXiv:2604.17327 (2026), https://www.alphaxiv.org/abs/2604.17327",
     "arXiv:2604.17327 (submitted 2026-04-19), https://arxiv.org/abs/2604.17327"),
    ("QuantHarness' negative Sharpe is its own reported AAPL result with no benchmark Sharpe published.",
     "QuantHarness's negative Sharpe is its own reported AAPL result with no benchmark Sharpe published, and InvestorBench's 0.445 is its seven-stock average under proprietary backbones, also without a buy-and-hold Sharpe."),
]:
    doc = doc.replace(a, b)

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(doc)
print("wrote", os.path.abspath(OUT), len(doc), "chars", doc.count("\n"), "lines")
