"""Zero-dependency local LM Studio client for Catastrophe Bond (ILS) desk briefings."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Sequence, Tuple

from .engine import CatBondQuote

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"


def _offline_briefing(quotes: Sequence[CatBondQuote]) -> str:
    lines = ["Offline ILS Structuring Note (LM Studio not detected):"]
    for q in quotes:
        lines.append(
            f"- {q.tranche_name}: EL={q.expected_loss_pct:.2f}%, "
            f"Wang={q.wang_spread_bps:.0f} bps ({q.multiple_to_el:.2f}x), "
            f"Lane={q.lane_spread_bps:.0f} bps, Total Coupon={q.total_coupon_pct:.2f}%."
        )
    if quotes:
        top = max(quotes, key=lambda x: x.multiple_to_el)
        lines.append(
            f"Highest spread-to-EL multiple is {top.tranche_name} ({top.multiple_to_el:.2f}x); "
            "senior tranches exhibit sharper tail-risk aversion uplift under the Wang transform."
        )
    return "\n".join(lines)


def explain_cat_bond_via_lm_studio(
    quotes: Sequence[CatBondQuote],
    base_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 15.0,
) -> Tuple[str, bool]:
    """Send Cat Bond tranche pricing summary to local LM Studio OpenAI-compatible endpoint."""
    summary = "\n".join(
        f"{q.tranche_name}: Attach={q.attachment_prob*100:.2f}%, EL={q.expected_loss_pct:.2f}%, "
        f"Wang={q.wang_spread_bps:.0f}bps ({q.multiple_to_el:.2f}x), Lane={q.lane_spread_bps:.0f}bps, Coupon={q.total_coupon_pct:.2f}%"
        for q in quotes
    )
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 320,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an Insurance-Linked Securities (ILS) structurer. Write a concise 3-bullet desk memo on tranche pricing, Wang vs Lane spread divergence, and tail-risk multiple.",
                },
                {"role": "user", "content": f"Cat Bond Tranche Quotes:\n{summary}"},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return (text or _offline_briefing(quotes), True)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return (_offline_briefing(quotes), False)
