"""Warm editorial HTML + inline SVG report for ISDA SIMM Initial Margin Calculator."""

from __future__ import annotations

from pathlib import Path

from .engine import SIMMReport


def render_simm_report_html(rep: SIMMReport, output_path: str | Path | None = None) -> str:
    """Render standalone warm SVG risk-class margin attribution & diversification chart."""
    items = [
        ("IR Margin", rep.class_margins["IR"], "#c2410c"),
        ("EQ Margin", rep.class_margins["EQ"], "#d97706"),
        ("FX Margin", rep.class_margins["FX"], "#7c2d12"),
        ("Standalone Sum", rep.standalone_sum_usd, "#9a3412"),
        ("Total SIMM IM", rep.total_simm_margin_usd, "#15803d"),
    ]
    w, h, pad_l, pad_r, pad_t, pad_b = 760, 250, 56, 24, 28, 42
    max_v = max(max(v for _, v, _ in items), 1.0) * 1.15
    step = (w - pad_l - pad_r) / len(items)
    bars = []
    for i, (lbl, v, col) in enumerate(items):
        x = pad_l + i * step + 18
        bw = max(36.0, step - 36)
        bh = max(4.0, (v / max_v) * (h - pad_t - pad_b))
        y = h - pad_b - bh
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="5" fill="{col}"/>'
            f'<text x="{x+bw/2:.1f}" y="{y-6:.1f}" font-size="11" text-anchor="middle" fill="#2c1d13">${v/1e6:.2f}M</text>'
            f'<text x="{x+bw/2:.1f}" y="{h-pad_b+18:.1f}" font-size="11" text-anchor="middle" fill="#6b4c3b">{lbl}</text>'
        )
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>ISDA SIMM Initial Margin Report</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fffaf4;color:#2c1d13;margin:0;padding:32px}}
.wrap{{max-width:920px;margin:0 auto;background:#fffdf9;border:1px solid #efd8c2;border-radius:16px;padding:28px}}
h1{{margin:0 0 6px;color:#7c2d12}} .sub{{color:#6b4c3b;margin:0 0 20px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:20px}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:14px}}
.kpi .lbl{{font-size:12px;color:#9a3412;text-transform:uppercase}} .kpi .val{{font-size:19px;font-weight:700;margin-top:4px}}
</style></head><body><div class="wrap">
<h1>ISDA SIMM Initial Margin &amp; Diversification Report</h1>
<p class="sub">Bilateral OTC Derivatives Margin Aggregation across Interest Rate, Equity, and FX Risk Classes</p>
<div class="grid">
  <div class="kpi"><div class="lbl">Total SIMM IM</div><div class="val">${rep.total_simm_margin_usd/1e6:.2f}M</div></div>
  <div class="kpi"><div class="lbl">Standalone Sum</div><div class="val">${rep.standalone_sum_usd/1e6:.2f}M</div></div>
  <div class="kpi"><div class="lbl">Diversification Save</div><div class="val">${rep.diversification_benefit_usd/1e6:.2f}M</div></div>
  <div class="kpi"><div class="lbl">Diversification %</div><div class="val">{rep.diversification_pct:.1%}</div></div>
</div>
<svg viewBox="0 0 {w} {h}" width="100%" style="background:#fffaf2;border:1px solid #f1dfce;border-radius:12px">
  {"".join(bars)}
</svg>
</div></body></html>
"""
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    return html
