# Interface mismatch evidence (before the capstone repair)

Generated from the unchanged reused modules (`corporate.py` = p1-final analysis.py, `portfolio.py` = p2-final engine.py)
by reading their own constants and functions. This file records the state before `market_inputs.py` existed.

| Shared concept | Corporate side (P1) | Investment side (P2) | Mismatch |
|---|---|---|---|
| Risk-free rate (10-year Treasury, DGS10) | 5.10% (obs 2026-10-15) | 5.28% (obs 2026-10-02, known 2026-10-05) | +18 bp |
| Equity risk premium | 4.14% (Damodaran implied, over the 10-year bond) | 4.00% (planning assumption, over the T-bill) | -14 bp, and a different base rate |
| Base rate that the ERP is added to | DGS10 5.10% | DGS3MO 4.19% | -91 bp |
| As-of date | price 2026-10-16, risk-free obs 2026-10-15 | decision date 2026-10-05 | 11 days |

Effect: the same global-equity return is 9.24% on the P1 convention (DGS10 + ERP) and 8.19% on the P2 convention (DGS3MO + ERP), before fees.

Command: `.\.venv\Scripts\python` reading `corporate.WACC_INPUTS`, `corporate.MARKET`, `portfolio.Inputs()` and `portfolio.rate_as_known(...)`.
