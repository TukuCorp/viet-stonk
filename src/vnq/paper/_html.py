"""vnq.paper._html: self-contained approve-list HTML (no external assets)."""

import html
from collections.abc import Mapping, Sequence
from datetime import date

from vnq.paper._types import ApprovalRecord, ProposedOrder

_PAGE_CSS = """
* { box-sizing: border-box; }
body { margin: 0; font-family: -apple-system, "Segoe UI", Roboto, sans-serif;
       background: #f4f6f8; color: #17202a; }
.wrap { max-width: 760px; margin: 0 auto; padding: 16px 12px 40px; }
h1 { font-size: 22px; margin: 8px 0 4px; }
.summary { color: #445; margin: 0 0 16px; font-size: 15px; }
.card { background: #fff; border: 1px solid #d5dbe1; border-radius: 12px;
        padding: 14px; margin: 0 0 14px; }
.card h2 { font-size: 18px; margin: 0 0 8px; }
.fields { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 16px;
          font-size: 14px; margin-bottom: 12px; }
.fields dt { color: #667; } .fields dd { margin: 0; font-weight: 600; }
.badge { display: inline-block; padding: 2px 10px; border-radius: 999px;
         font-size: 12px; font-weight: 700; background: #eef1f4; color: #445; }
.badge.approved { background: #d9f2e3; color: #116333; }
.badge.rejected { background: #fbdcdc; color: #9c1c1c; }
.badge.edited { background: #fff0cf; color: #8a5a00; }
.badge.pending { background: #eef1f4; color: #445; }
form label { display: block; font-size: 13px; color: #445; margin: 8px 0; }
form input { width: 100%; min-height: 44px; padding: 8px; font-size: 16px;
             border: 1px solid #b9c2cb; border-radius: 8px; margin-top: 2px; }
.actions { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
button { flex: 1 1 30%; min-height: 48px; font-size: 16px; font-weight: 700;
         border: 0; border-radius: 8px; cursor: pointer; }
.btn-approve { background: #1a7f4b; color: #fff; }
.btn-reject { background: #c23b3b; color: #fff; }
.btn-edit { background: #e8a13a; color: #fff; }
@media (max-width: 480px) {
  .fields { grid-template-columns: 1fr; }
  .wrap { padding: 10px 8px 32px; }
}
""".strip()


def _fmt_money(value: float) -> str:
    amount = float(value)
    return f"{amount:,.0f}" if amount.is_integer() else f"{amount:,.2f}"


def render_approve_html(
    orders: Sequence[ProposedOrder],
    decisions: Mapping[str, ApprovalRecord],
    *,
    batch_date: date,
    ledger_nav_vnd: float,
    token: str = "",
) -> str:
    """Self-contained responsive page (mobile-safe at 390px, zero externals).

    The server refuses a decision without its `token`; a page saved to disk has none.
    """
    esc = html.escape
    cards = []
    for order in orders:
        decision = decisions.get(order.order_id)
        status = decision.status if decision is not None else "pending"
        fields = [
            ("Side", esc(order.side)),
            ("Shares", f"{order.shares:,}"),
            ("Limit price (VND)", _fmt_money(order.limit_price_vnd)),
            ("Notional (VND)", _fmt_money(order.est_notional_vnd)),
            ("Est. fee (VND)", _fmt_money(order.est_fee_vnd)),
            ("Band (VND)", f"{_fmt_money(order.band_low)} – {_fmt_money(order.band_high)}"),
            ("ADTV participation", f"{float(order.adtv_pct):.2f}%"),
            ("Order ID", esc(order.order_id)),
            ("Reason", esc(order.reason)),
        ]
        rows = "".join(
            f"<div><dt>{esc(label)}</dt><dd>{value}</dd></div>" for label, value in fields
        )
        decided_by = ""
        if decision is not None:
            decided_by = (
                f"<p>By {esc(decision.approver)} at "
                f"{esc(decision.timestamp_utc.isoformat())}</p>"
            )
        cards.append(
            '<section class="card">'
            f"<h2>{esc(order.ticker)} "
            f'<span class="badge {esc(status)}">{esc(status.title())}</span></h2>'
            f'<dl class="fields">{rows}</dl>{decided_by}'
            '<form method="post" action="/decide">'
            f'<input type="hidden" name="order_id" value="{esc(order.order_id)}">'
            f'<input type="hidden" name="token" value="{esc(token)}">'
            '<label>Approver<input name="approver" required autocomplete="name"></label>'
            f'<label>Shares (leave blank = {order.shares:,})'
            '<input name="shares" type="number" min="100" step="100" inputmode="numeric"></label>'
            '<label>Price VND (only for edits)'
            '<input name="price_vnd" type="number" min="0" step="any" inputmode="decimal"></label>'
            '<label>Note<input name="note"></label>'
            '<div class="actions">'
            '<button class="btn-approve" type="submit" name="status" value="approved">Approve</button>'
            '<button class="btn-reject" type="submit" name="status" value="rejected">Reject</button>'
            '<button class="btn-edit" type="submit" name="status" value="edited">Edit</button>'
            "</div></form></section>"
        )
    body_cards = "\n".join(cards) if cards else "<p>No proposed orders for this batch.</p>"
    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>Paper orders {batch_date.isoformat()}</title>\n"
        f"<style>{_PAGE_CSS}</style>\n</head>\n<body>\n<main class=\"wrap\">\n"
        f"<h1>Approve paper orders — {esc(batch_date.isoformat())}</h1>\n"
        f"<p class=\"summary\">Ledger NAV: {_fmt_money(ledger_nav_vnd)} VND · "
        f"{len(orders)} order(s). A human must approve every line before "
        "execution (Circular 121).</p>\n"
        f"{body_cards}\n</main>\n</body>\n</html>\n"
    )
