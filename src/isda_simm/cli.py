"""CLI entrypoint for ISDA SIMM Initial Margin Calculator."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import compute_isda_simm, sample_otc_derivatives_book
from .report import render_simm_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="isda-simm", description="ISDA SIMM OTC Initial Margin Aggregator.")
    parser.add_argument("--report", type=str, default=None)
    args = parser.parse_args(argv)

    rep = compute_isda_simm(sample_otc_derivatives_book())
    print(
        f"ISDA SIMM: TotalIM=${rep.total_simm_margin_usd:,.0f} "
        f"(Standalone=${rep.standalone_sum_usd:,.0f}, DivBenefit={rep.diversification_pct:.1%})"
    )
    if args.report:
        render_simm_report_html(rep, args.report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
