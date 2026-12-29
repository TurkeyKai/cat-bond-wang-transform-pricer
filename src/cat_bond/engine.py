"""Zero-dependency Catastrophe Bond (ILS) Wang Transform & Lane Financial Pricing Engine."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class CatBondSpec:
    tranche_name: str
    principal: float = 100_000_000.0
    attachment: float = 200_000_000.0
    exhaustion: float = 400_000_000.0
    poisson_lambda: float = 0.65  # expected cat events/year
    pareto_scale: float = 120_000_000.0
    pareto_alpha: float = 2.4
    wang_lambda: float = 0.55  # market price of catastrophe risk
    risk_free_rate: float = 0.045


@dataclass(frozen=True)
class CatBondQuote:
    tranche_name: str
    attachment_prob: float
    exhaustion_prob: float
    expected_loss_pct: float
    wang_spread_bps: float
    lane_spread_bps: float
    total_coupon_pct: float
    multiple_to_el: float


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    """Acklam-free bisection inverse standard normal CDF accurate to 1e-10."""
    p = min(1.0 - 1e-12, max(1e-12, p))
    lo, hi = -8.0, 8.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if _norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def wang_transform_prob(exceedance_prob: float, market_price_lambda: float) -> float:
    """Wang (2000) risk-adjusted exceedance probability S*(x) = Phi(Phi^-1(S(x)) + lambda)."""
    if exceedance_prob <= 0.0:
        return 0.0
    if exceedance_prob >= 1.0:
        return 1.0
    return _norm_cdf(_norm_ppf(exceedance_prob) + market_price_lambda)


def _sample_poisson(lam: float, rng: random.Random) -> int:
    l_exp = math.exp(-lam)
    k, p = 0, 1.0
    while p > l_exp:
        k += 1
        p *= rng.random()
    return k - 1


def price_cat_bond(spec: CatBondSpec, n_years: int = 4000, seed: int = 42) -> CatBondQuote:
    """Simulate compound Poisson-Pareto annual cat losses and price ILS tranche via Wang & Lane."""
    if spec.principal <= 0.0 or spec.exhaustion <= spec.attachment or spec.pareto_alpha <= 1.0:
        raise ValueError("Invalid CatBondSpec parameters")
    rng = random.Random(seed)
    layer = spec.exhaustion - spec.attachment
    loss_fracs: List[float] = []
    att_hits = 0
    exh_hits = 0

    for _ in range(n_years):
        n_ev = _sample_poisson(spec.poisson_lambda, rng)
        agg = 0.0
        for _ in range(n_ev):
            u = max(1e-9, rng.random())
            sev = spec.pareto_scale * ((u ** (-1.0 / spec.pareto_alpha)) - 1.0)
            agg += sev
        if agg > spec.attachment:
            att_hits += 1
        if agg >= spec.exhaustion:
            exh_hits += 1
        tranche_loss = min(layer, max(0.0, agg - spec.attachment)) / layer
        loss_fracs.append(tranche_loss)

    p_att = att_hits / n_years
    p_exh = exh_hits / n_years
    el = sum(loss_fracs) / n_years

    # Numerical integration of Wang-transformed survival curve S*(u) over u in [0, 1]
    n_grid = 25
    wang_el = 0.0
    for i in range(n_grid):
        u = (i + 0.5) / n_grid
        s_u = sum(1 for x in loss_fracs if x > u) / n_years
        wang_el += wang_transform_prob(s_u, spec.wang_lambda) * (1.0 / n_grid)

    # Lane Financial empirical ILS model: Spread = EL + gamma * (PFL^alpha) * (CEL^beta)
    cel = (el / p_att) if p_att > 1e-6 else 0.0
    lane_spread = el + 0.55 * (p_att ** 0.50) * (cel ** 0.45)

    wang_bps = wang_el * 10000.0
    lane_bps = lane_spread * 10000.0
    coupon_pct = (spec.risk_free_rate + wang_el) * 100.0
    mult = (wang_el / el) if el > 1e-9 else 0.0

    return CatBondQuote(
        tranche_name=spec.tranche_name,
        attachment_prob=p_att,
        exhaustion_prob=p_exh,
        expected_loss_pct=el * 100.0,
        wang_spread_bps=wang_bps,
        lane_spread_bps=lane_bps,
        total_coupon_pct=coupon_pct,
        multiple_to_el=mult,
    )


def demo_cat_bond_tranches() -> List[CatBondSpec]:
    return [
        CatBondSpec("Class C (Junior $150M-$250M)", attachment=150_000_000.0, exhaustion=250_000_000.0),
        CatBondSpec("Class B (Mezz $250M-$450M)", attachment=250_000_000.0, exhaustion=450_000_000.0),
        CatBondSpec("Class A (Senior $450M-$750M)", attachment=450_000_000.0, exhaustion=750_000_000.0),
    ]
