"""Shared market inputs: one risk-free rate, one ERP, one as-of date for both components.

Capstone repair of the P1/P2 mismatch recorded in docs/evidence/interface-mismatch-before.md.
Conventions (one definition each):
- Risk-free rate = DGS10 (10-year Treasury). ERP is Damodaran's implied premium over that same bond.
- Equity expected return = risk-free + beta x ERP (VT beta = 1 by definition; ACI beta from corporate.py).
- Rates are decimals (0.051 = 5.10%). Only values known on or before AS_OF are admitted.
Education only, not investment advice.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MARKET_CSV = ROOT / "data" / "market_as_known.csv"

AS_OF = "2026-10-16"  # frozen at P1's price date; stale versus the submission date (named limitation)
SERIES = ("DGS10", "DGS3MO", "BAA", "ERP", "ACI_PRICE")


def load(as_of: str = AS_OF, path=MARKET_CSV) -> dict:
    """Latest value of each series known on as_of. Fails loudly if any series is missing."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    out = {"as_of": as_of, "lineage": {}}
    for sid in SERIES:
        ok = [r for r in rows if r["series_id"] == sid
              and r["as_known_on"] <= as_of and r["observation_date"] <= as_of]
        if not ok:
            raise ValueError(f"No {sid} value was known on {as_of}.")
        r = max(ok, key=lambda r: (r["observation_date"], r["as_known_on"]))
        if r["unit"] not in ("pct", "usd"):
            raise ValueError(f"{sid}: unknown unit {r['unit']!r}.")
        out[sid] = float(r["value"]) / 100 if r["unit"] == "pct" else float(r["value"])
        out["lineage"][sid] = r
    out["risk_free"], out["erp"] = out["DGS10"], out["ERP"]
    return out


MARKET = load()
