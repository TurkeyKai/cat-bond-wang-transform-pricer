"""CLI for Catastrophe Bond Wang Transform Pricer."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

from .engine import demo_cat_bond_tranches, price_cat_bond
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_cat_bond_via_lm_studio
from .report import generate_html_report


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Catastrophe Bond (ILS) Wang Transform & Lane Spread Pricer")
    parser.add_argument("--years", type=int, default=4000)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)

    quotes = [price_cat_bond(t, n_years=args.years) for t in demo_cat_bond_tranches()]
    print(f"=== Catastrophe Bond (ILS) Pricing ({args.years} simulated cat years) ===")
    for q in quotes:
        print(f"  {q.tranche_name:30s} | EL={q.expected_loss_pct:5.2f}% | Wang={q.wang_spread_bps:6.0f}bps ({q.multiple_to_el:.2f}x) | Lane={q.lane_spread_bps:6.0f}bps")
    brief, live = (None, False)
    if args.lm_studio:
        brief, live = explain_cat_bond_via_lm_studio(quotes, base_url=args.lm_studio_url, model=args.model)
        print(f"\n{brief}")
    if args.report is not None:
        generate_html_report(quotes, briefing=brief, used_lm_studio=live, output_path=args.report)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
