# ISDA SIMM OTC Derivatives Initial Margin Calculator

[![CI](https://github.com/TurkeyKai/isda-simm-initial-margin-calculator/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/isda-simm-initial-margin-calculator/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Bilateral OTC Initial Margin, Concentration Thresholds & Cross-Class Diversification (EN + 中文详解)**  
> Pure-Python variance-covariance **ISDA SIMM** initial margin engine aggregating Interest Rate (IR), Equity (EQ), and FX delta sensitivities with concentration scaling ($\text{CR} = \max(1, \sqrt{|S|/T})$), intra-bucket correlations, cross-class correlation matrices, and exact diversification benefit.  
> 场外衍生品 ISDA SIMM 初始保证金（Initial Margin）聚合引擎：零依赖计算利率、权益、外汇敏感度加权、集中度惩罚与跨资产相关性分散收益。

```bash
PYTHONPATH=src python3 -m isda_simm --report docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
