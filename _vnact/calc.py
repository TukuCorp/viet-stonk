"""Throwaway calc for vnact-core.md. Run: python -X utf8 _vnact/calc.py"""
import math

PRICES = {  # VND, dated closes (see report sources)
    "E1VFVN30": 31640,    # CafeF HOSE page 07/12/2026
    "FUEKIV30": 12350,    # 04/12/2026 close
    "FUEMAV30": 22310,    # 01/12/2026 close
}
CORE_PCT = 0.75
accounts = [100_000_000, 300_000_000, 500_000_000]

def lots_for(amount, price):
    lot_cost = price * 100
    n = math.floor(amount / lot_cost)
    return n, n * 100, n * lot_cost, amount - n * lot_cost

for acct in accounts:
    core = int(acct * CORE_PCT)
    print(f"ACCOUNT {acct/1e6:.0f}m core75={core/1e6:.0f}m  alt15={acct*0.15/1e6:.0f}m liq10={acct*0.10/1e6:.0f}m")
    for t, p in PRICES.items():
        n, units, val, resid = lots_for(core, p)
        print(f"  {t:9s} @{p:6d} lot={p*100:9,} lots={n:3d} units={units:6,} value={val:,} resid={resid:,}")
    # TCBS cost illustration on core lump
    print(f"  TCBS buy0.03% on {core:,}: {core*0.0003:,.0f}  sell(0.03+0.10)%: {core*0.0013:,.0f}")

print("\nDCA ticket costs TCBS: buy fee 0.03%, sell 0.03%+0.1% tax")
for t in (10_000_000, 25_000_000, 50_000_000):
    print(f"  ticket {t/1e6:.0f}m buy={t*0.0003:,.0f} sell={t*0.0013:,.0f} roundtrip={t*0.0016:,.0f} ({t*0.0016/t*100:.2f}%)")

print("\nBREAK-EVEN lump sum: one-time spread-diff cost vs annual fee saving")
# spread diffs (bps, round-trip full-spread diff): KIM 255-3=252; MA 74-3=71
cases = [
    ("FUEKIV30 vs E1, mgmt diff 10bps", 252, 10),
    ("FUEKIV30 vs E1, brief premise 26bps", 252, 26),
    ("FUEMAV30 vs E1, mgmt diff 5bps", 71, 5),
    ("FUEMAV30 vs E1, TER~equal 1bp", 71, 1),
]
for name, cost_bps, save_bps in cases:
    print(f"  {name}: T={cost_bps/save_bps:.1f} yrs")
for acct, core in [(100e6,75e6),(300e6,225e6),(500e6,375e6)]:
    kim_cost = core*0.0252; ma_cost = core*0.0071
    print(f"  acct {acct/1e6:.0f}m core={core/1e6:.0f}m: KIM extra spread cost={kim_cost:,.0f} "
          f"save@10bp/yr={core*0.0010:,.0f} save@26bp/yr={core*0.0026:,.0f} | MA cost={ma_cost:,.0f} save@5bp/yr={core*0.0005:,.0f}")

print("\nDCA effect: average tranche age ~ horizon/2 -> effective programme years ~2x lump T (approx)")
for name, cost_bps, save_bps in cases[:3]:
    print(f"  {name}: nominal DCA programme ~{2*cost_bps/save_bps:.0f} yrs")

print("\nDec-01-2026 volume context (etf.com.vn/HOSE):")
for t,p,units in [("E1VFVN30",32110,510000),("FUEKIV30",12400,2600),("FUEMAV30",22310,3000)]:
    dayval = p*units
    print(f"  {t}: units={units:,} dayvalue={dayval:,}")
    for tk in (10e6,25e6,50e6):
        print(f"    ticket {tk/1e6:.0f}m = {tk/dayval*100:.1f}% of that session value")
print("10d median ADTV to 27/11: E1 23.1bn KIM 0.03bn MA 0.04bn -> 50m ticket = 167% of KIM median day, 0.2% of E1")
print(f"  KIM 50m / 0.03bn = {50/30:.1f}x a median KIM day; E1 50m/23.1bn = {50/23100*100:.2f}%")

print("\nVEOF tranche fees (official current): <365d 2%, 365-729d 1%, >=730d 0%")
for amt in (15e6,45e6,75e6):
    print(f"  sleeve {amt/1e6:.0f}m: redeem<1y fee={amt*0.02:,.0f} 1-2y={amt*0.01:,.0f} >=730d=0 ; mgmt 1.75%/yr={amt*0.0175:,.0f}/yr")

print("\nDeposit illustration (assumption, not a quote): 10% sleeve at 6.0%/yr gross simple")
for acct in accounts:
    d = acct*0.10
    print(f"  acct {acct/1e6:.0f}m deposit={d/1e6:.0f}m interest/yr@6%={d*0.06:,.0f} @5.2%={d*0.052:,.0f} @6.8%={d*0.068:,.0f}")
