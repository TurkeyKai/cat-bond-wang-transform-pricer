"""Catastrophe Bond (ILS) Pricing via Wang Transform & Lane Spread Model."""

from .engine import (
    CatBondSpec,
    CatBondQuote,
    demo_cat_bond_tranches,
    price_cat_bond,
    wang_transform_prob,
)
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_cat_bond_via_lm_studio
from .report import generate_html_report

__all__ = [
    "DEFAULT_LM_STUDIO_URL",
    "CatBondSpec",
    "CatBondQuote",
    "wang_transform_prob",
    "price_cat_bond",
    "demo_cat_bond_tranches",
    "explain_cat_bond_via_lm_studio",
    "generate_html_report",
]
