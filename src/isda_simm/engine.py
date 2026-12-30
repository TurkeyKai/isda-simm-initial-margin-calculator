"""Pure-Python ISDA SIMM Variance-Covariance Initial Margin Engine (IR, Equity, FX)."""

from __future__ import annotations

import math
from dataclasses import dataclass

# Simplified ISDA SIMM v2.6-style risk weights & concentration thresholds ($M)
RISK_WEIGHTS = {
    "IR": {"2Y": 65.0, "5Y": 55.0, "10Y": 52.0, "30Y": 56.0},
    "EQ": {"LargeCap": 23.0, "TechGrowth": 29.0, "Index": 18.0},
    "FX": {"G10": 8.4, "EM": 12.5},
}
INTRA_CORR = {"IR": 0.72, "EQ": 0.25, "FX": 0.50}
CROSS_CLASS_CORR = {
    ("IR", "EQ"): 0.19,
    ("IR", "FX"): 0.15,
    ("EQ", "FX"): 0.22,
}
CONCENTRATION_THRESH_USD = {"IR": 250_000.0, "EQ": 500_000.0, "FX": 600_000.0}


@dataclass(frozen=True)
class Sensitivity:
    """Risk-factor delta sensitivity (in USD per 1 bp for IR, or USD per 1% move for EQ/FX)."""

    risk_class: str  # IR | EQ | FX
    bucket: str
    amount_usd: float


@dataclass(frozen=True)
class SIMMReport:
    """Complete ISDA SIMM Initial Margin decomposition & diversification benefit."""

    class_margins: dict[str, float]
    standalone_sum_usd: float
    total_simm_margin_usd: float
    diversification_benefit_usd: float
    diversification_pct: float


def _class_corr(c1: str, c2: str) -> float:
    if c1 == c2:
        return 1.0
    return CROSS_CLASS_CORR.get((c1, c2), CROSS_CLASS_CORR.get((c2, c1), 0.0))


def compute_isda_simm(sensitivities: list[Sensitivity]) -> SIMMReport:
    """Aggregate weighted sensitivities within buckets and across risk classes using SIMM quadratic formulas."""
    if not sensitivities:
        raise ValueError("Sensitivities list cannot be empty.")

    by_class_bucket: dict[str, dict[str, float]] = {"IR": {}, "EQ": {}, "FX": {}}
    for s in sensitivities:
        if s.risk_class not in RISK_WEIGHTS:
            raise ValueError(f"Unsupported risk class: {s.risk_class}")
        if s.bucket not in RISK_WEIGHTS[s.risk_class]:
            raise ValueError(f"Unsupported bucket {s.bucket} for {s.risk_class}")
        by_class_bucket[s.risk_class][s.bucket] = by_class_bucket[s.risk_class].get(s.bucket, 0.0) + s.amount_usd

    class_margins: dict[str, float] = {}
    for rc, bmap in by_class_bucket.items():
        if not bmap:
            class_margins[rc] = 0.0
            continue
        thresh = CONCENTRATION_THRESH_USD[rc]
        ws: list[float] = []
        for bkt, net_sens in bmap.items():
            rw = RISK_WEIGHTS[rc][bkt]
            cr = max(1.0, math.sqrt(abs(net_sens) / thresh))
            ws.append(net_sens * rw * cr)
        rho = INTRA_CORR[rc]
        q = 0.0
        for i in range(len(ws)):
            for j in range(len(ws)):
                q += (1.0 if i == j else rho) * ws[i] * ws[j]
        class_margins[rc] = round(math.sqrt(max(0.0, q)), 2)

    classes = list(class_margins.keys())
    tot_q = 0.0
    for c1 in classes:
        for c2 in classes:
            tot_q += _class_corr(c1, c2) * class_margins[c1] * class_margins[c2]
    total_im = math.sqrt(max(0.0, tot_q))
    standalone = sum(class_margins.values())
    div_ben = max(0.0, standalone - total_im)
    div_pct = (div_ben / standalone) if standalone > 1e-9 else 0.0

    return SIMMReport(
        class_margins=class_margins,
        standalone_sum_usd=round(standalone, 2),
        total_simm_margin_usd=round(total_im, 2),
        diversification_benefit_usd=round(div_ben, 2),
        diversification_pct=round(div_pct, 4),
    )


def sample_otc_derivatives_book() -> list[Sensitivity]:
    """Multi-asset dealer OTC portfolio with offsetting 2Y/10Y rates + Equity & FX deltas."""
    return [
        Sensitivity("IR", "2Y", -85_000.0),
        Sensitivity("IR", "5Y", 120_000.0),
        Sensitivity("IR", "10Y", 165_000.0),
        Sensitivity("EQ", "LargeCap", 180_000.0),
        Sensitivity("EQ", "TechGrowth", -95_000.0),
        Sensitivity("EQ", "Index", 110_000.0),
        Sensitivity("FX", "G10", 240_000.0),
        Sensitivity("FX", "EM", -75_000.0),
    ]
