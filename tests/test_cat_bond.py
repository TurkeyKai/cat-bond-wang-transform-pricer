"""Unit tests for cat_bond."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from cat_bond import (
    CatBondSpec,
    demo_cat_bond_tranches,
    explain_cat_bond_via_lm_studio,
    generate_html_report,
    price_cat_bond,
    wang_transform_prob,
)
from cat_bond.cli import main as cli_main


class TestCatBond(unittest.TestCase):
    def test_wang_transform_increases_exceedance_prob_for_positive_lambda(self) -> None:
        p = 0.05
        p_star = wang_transform_prob(p, 0.50)
        self.assertGreater(p_star, p)
        self.assertAlmostEqual(wang_transform_prob(p, 0.0), p, places=6)

    def test_senior_tranche_has_lower_el_and_spread_than_junior(self) -> None:
        quotes = [price_cat_bond(t, n_years=2500, seed=42) for t in demo_cat_bond_tranches()]
        junior, mezz, senior = quotes
        self.assertGreater(junior.expected_loss_pct, mezz.expected_loss_pct)
        self.assertGreater(mezz.expected_loss_pct, senior.expected_loss_pct)
        self.assertGreater(junior.wang_spread_bps, senior.wang_spread_bps)

    def test_wang_spread_exceeds_expected_loss_positive_risk_premium(self) -> None:
        q = price_cat_bond(demo_cat_bond_tranches()[1], n_years=2500, seed=7)
        self.assertGreater(q.wang_spread_bps, q.expected_loss_pct * 100.0)
        self.assertGreater(q.multiple_to_el, 1.0)

    def test_attachment_probability_exceeds_exhaustion_probability(self) -> None:
        q = price_cat_bond(demo_cat_bond_tranches()[0], n_years=2000, seed=11)
        self.assertGreaterEqual(q.attachment_prob, q.exhaustion_prob)

    def test_invalid_tranche_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            price_cat_bond(CatBondSpec("Bad", attachment=400.0, exhaustion=200.0))

    def test_warm_svg_html_report_generation(self) -> None:
        quotes = [price_cat_bond(t, n_years=1000, seed=5) for t in demo_cat_bond_tranches()]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "catbond.html"
            doc = generate_html_report(quotes, output_path=out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", doc)
            self.assertIn("Catastrophe Bond", doc)

    def test_lm_studio_offline_fallback(self) -> None:
        quotes = [price_cat_bond(t, n_years=1000, seed=5) for t in demo_cat_bond_tranches()]
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            txt, live = explain_cat_bond_via_lm_studio(quotes)
        self.assertFalse(live)
        self.assertIn("Offline ILS Structuring Note", txt)

    def test_lm_studio_live_mock(self) -> None:
        quotes = [price_cat_bond(t, n_years=1000, seed=5) for t in demo_cat_bond_tranches()]

        class _Resp(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return None

        payload = json.dumps({"choices": [{"message": {"content": "Senior tranche commands higher EL multiple."}}]}).encode()
        with patch("urllib.request.urlopen", return_value=_Resp(payload)):
            txt, live = explain_cat_bond_via_lm_studio(quotes, model="qwen2.5-7b")
        self.assertTrue(live)
        self.assertIn("EL multiple", txt)

    def test_cli_with_lm_studio_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cat_cli.html"
            with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
                rc = cli_main(["--years", "500", "--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            self.assertIn("ILS Structuring Memo", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
