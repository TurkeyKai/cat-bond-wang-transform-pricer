"""Warm editorial HTML + SVG report for Catastrophe Bond Wang Transform Pricer."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Sequence

from .engine import CatBondQuote


def _spread_svg(quotes: Sequence[CatBondQuote]) -> str:
    w, h = 720, 44 + len(quotes) * 48
    max_s = max((max(q.wang_spread_bps, q.lane_spread_bps) for q in quotes), default=500.0) or 1.0
    bars = []
    for idx, q in enumerate(quotes):
        y = 20 + idx * 48
        bw = (q.wang_spread_bps / max_s) * 350
        bars.append(
            f'<text x="16" y="{y + 18}" font-size="12" fill="#3d2b1f" font-weight="700">{q.tranche_name}</text>'
            f'<rect x="245" y="{y + 4}" width="{max(10.0, bw):.1f}" height="22" rx="6" fill="#c2410c"/>'
            f'<text x="{253 + max(10.0, bw):.1f}" y="{y + 19}" font-size="12" fill="#7c2d12" font-weight="700">{q.wang_spread_bps:.0f} bps (EL={q.expected_loss_pct:.2f}%)</text>'
        )
    return f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg"><rect width="{w}" height="{h}" rx="12" fill="#fffcf8" stroke="#efd8c2"/>{"".join(bars)}</svg>'


def generate_html_report(
    quotes: Sequence[CatBondQuote],
    briefing: Optional[str] = None,
    used_lm_studio: bool = False,
    output_path: Optional[Path] = None,
) -> str:
    rows = "".join(
        f"<tr><td><strong>{q.tranche_name}</strong></td><td>{q.attachment_prob*100:.2f}%</td><td>{q.expected_loss_pct:.2f}%</td>"
        f"<td><strong>{q.wang_spread_bps:.0f} bps</strong></td><td>{q.lane_spread_bps:.0f} bps</td><td>{q.multiple_to_el:.2f}x</td><td>{q.total_coupon_pct:.2f}%</td></tr>"
        for q in quotes
    )
    brief_html = ""
    if briefing:
        src = "Local LM Studio Live" if used_lm_studio else "Offline Deterministic Fallback"
        brief_html = f'<div style="margin-top:18px;padding:14px 16px;background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;"><h2>ILS Structuring Memo ({src})</h2><pre style="white-space:pre-wrap;font-family:inherit;margin:0;">{briefing}</pre></div>'
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>Catastrophe Bond (ILS) Pricing Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:linear-gradient(135deg,#fdfaf5,#fff4e6,#fae8d0);color:#3d2b1f;margin:0;padding:32px;}}
.wrap{{max-width:960px;margin:0 auto;background:#fffcf8;border:1px solid #efd8c2;border-radius:18px;padding:32px;}}
h1{{color:#7c2d12;margin-top:0;}} h2{{color:#9a3412;border-bottom:1px solid #efd8c2;padding-bottom:6px;}}
table{{width:100%;border-collapse:collapse;margin-top:12px;}} th,td{{padding:9px 12px;border-bottom:1px solid #f3e2cf;text-align:left;}} th{{background:#fff4e6;color:#7c2d12;}}
</style></head><body><div class="wrap">
<h1>Catastrophe Bond (ILS) Wang Transform &amp; Lane Pricing</h1>
<h2>Risk Spread by Attachment Tranche</h2>
{_spread_svg(quotes)}
<table><thead><tr><th>Tranche</th><th>Attach Prob</th><th>Expected Loss</th><th>Wang Spread</th><th>Lane Spread</th><th>Spread/EL</th><th>Total Coupon</th></tr></thead>
<tbody>{rows}</tbody></table>
{brief_html}
</div></body></html>"""
    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding="utf-8")
    return html
