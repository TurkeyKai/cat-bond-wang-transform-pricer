"""Unit tests for cat_bond."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from cat_bond import CatBondSpec, demo_cat_bond_tranches, generate_html_report, price_cat_bond, wang_transform_prob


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


if __name__ == "__main__":
    unittest.main()
