"""The two tables in the judging note add up, by row and by column."""

from pathlib import Path

NOTE = Path("research/2027-01-01_judging-one-year-of-filings.md").read_text(encoding="utf-8")


def table(head: str) -> dict[str, list[int]]:
    lines = NOTE[NOTE.index(head):].split("\n\n")[0].splitlines()[2:]
    cells = [[c.strip() for c in line.strip("|").split("|")] for line in lines]
    return {c[0]: [int(n.replace(",", "")) for n in c[1:]] for c in cells}


by_exchange, by_month = table("| Type | HOSE"), table("| Type | Jan")
total = by_exchange.pop("total")
month_total = by_month.pop("total")
assert [sum(c) for c in zip(*by_exchange.values(), strict=True)] == total, "a column by exchange does not add up"
assert [sum(c) for c in zip(*by_month.values(), strict=True)] == month_total, "a month does not add up"
assert all(sum(row[:-1]) == row[-1] for row in by_exchange.values()), "a row by exchange does not add up"
assert all(sum(by_month[name]) == row[-1] for name, row in by_exchange.items()), "a type differs between the tables"
print(f"{total[-1]} by exchange, {sum(month_total)} by month")
