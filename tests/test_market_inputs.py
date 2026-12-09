"""Shared market inputs: one risk-free rate, ERP and as-of date for both components."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import corporate as C  # noqa: E402
import market_inputs as M  # noqa: E402
import portfolio as P  # noqa: E402


def test_frozen_values_as_known_on_2026_10_16():
    m = M.load()
    assert m["as_of"] == "2026-10-16"
    assert m["risk_free"] == pytest.approx(0.0510) and m["erp"] == pytest.approx(0.0414)
    assert m["DGS3MO"] == pytest.approx(0.0428) and m["BAA"] == pytest.approx(0.0647)
    assert m["ACI_PRICE"] == pytest.approx(13.09)


def test_point_in_time_rule_blocks_values_not_yet_known():
    with pytest.raises(ValueError):
        M.load("2026-10-15")  # DGS10 for Oct 15 was only published Oct 16


def test_unknown_unit_fails_loudly(tmp_path):
    bad = tmp_path / "m.csv"
    text = M.MARKET_CSV.read_text(encoding="utf-8").replace(",5.10,pct,", ",5.10,bp,")
    bad.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        M.load(path=bad)


def test_corporate_reads_the_shared_inputs():
    assert C.WACC_INPUTS["risk_free"] == M.MARKET["risk_free"]
    assert C.WACC_INPUTS["erp"] == M.MARKET["erp"]
    assert C.MARKET["price"] == M.MARKET["ACI_PRICE"]
    assert C.MARKET["price_date"] == M.AS_OF


def test_portfolio_capstone_inputs_use_one_equity_convention():
    """VT = DGS10 + ERP - fee, the same base and premium as ACI's cost of equity (beta x ERP over DGS10)."""
    r = P.run(P.capstone_inputs())
    m = M.MARKET
    assert r["expected_returns"]["VT"] == pytest.approx(m["risk_free"] + m["erp"] - 0.0006)
    assert r["expected_returns"]["BIL"] == pytest.approx(m["DGS3MO"] - 0.001353)
    assert r["expected_returns"]["IEF"] == pytest.approx(m["risk_free"] - 0.0015)
    w = C.wacc_build()
    assert w["cost_of_equity"] == pytest.approx(m["risk_free"] + w["levered_beta"] * m["erp"])


def test_tbill_stress_shifts_the_shared_value_not_the_old_p2_file():
    inp = P._apply(P.capstone_inputs(), {"tbill_shift": -0.005})
    assert inp.tbill_yield_override == pytest.approx(M.MARKET["DGS3MO"] - 0.005)


def test_erp_stress_is_relative_to_base():
    inp = P._apply(P.capstone_inputs(), {"erp_shift": 0.01})
    assert inp.equity_risk_premium == pytest.approx(M.MARKET["erp"] + 0.01)
