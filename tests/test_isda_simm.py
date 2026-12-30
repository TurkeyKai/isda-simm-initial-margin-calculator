"""Unit tests for ISDA SIMM Initial Margin Calculator."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from isda_simm import Sensitivity, compute_isda_simm, render_simm_report_html, sample_otc_derivatives_book


class TestISDASIMM(unittest.TestCase):
    def test_multi_class_diversification_strictly_below_standalone_sum(self) -> None:
        rep = compute_isda_simm(sample_otc_derivatives_book())
        self.assertLess(rep.total_simm_margin_usd, rep.standalone_sum_usd)
        self.assertGreater(rep.diversification_benefit_usd, 0.0)

    def test_exact_offsetting_trade_in_same_bucket_zeroes_margin(self) -> None:
        rep = compute_isda_simm([Sensitivity("IR", "10Y", 100_000.0), Sensitivity("IR", "10Y", -100_000.0)])
        self.assertEqual(rep.total_simm_margin_usd, 0.0)

    def test_sign_symmetry_long_vs_short_produces_identical_margin(self) -> None:
        pos = compute_isda_simm([Sensitivity("EQ", "LargeCap", 150_000.0)])
        neg = compute_isda_simm([Sensitivity("EQ", "LargeCap", -150_000.0)])
        self.assertAlmostEqual(pos.total_simm_margin_usd, neg.total_simm_margin_usd, places=2)

    def test_concentration_factor_causes_superlinear_margin_growth(self) -> None:
        small = compute_isda_simm([Sensitivity("IR", "10Y", 100_000.0)]).total_simm_margin_usd
        huge = compute_isda_simm([Sensitivity("IR", "10Y", 1_000_000.0)]).total_simm_margin_usd
        self.assertGreater(huge, small * 10.0)

    def test_single_risk_class_has_zero_cross_class_diversification(self) -> None:
        rep = compute_isda_simm([Sensitivity("FX", "G10", 200_000.0)])
        self.assertAlmostEqual(rep.total_simm_margin_usd, rep.standalone_sum_usd, places=2)

    def test_empty_sensitivities_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_isda_simm([])

    def test_unknown_bucket_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_isda_simm([Sensitivity("IR", "99Y", 10_000.0)])

    def test_warm_svg_report_renders(self) -> None:
        rep = compute_isda_simm(sample_otc_derivatives_book())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "simm.html"
            html = render_simm_report_html(rep, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)


if __name__ == "__main__":
    unittest.main()
