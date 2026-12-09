"""Cross-component tests: the corporate and investment components share inputs and one contract."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ai_monitor as A  # noqa: E402
import corporate as C  # noqa: E402
import engine as E  # noqa: E402
import market_inputs as M  # noqa: E402

GOOD = {"identical_sales_ex_fuel_pct": 0.5, "adj_ebitda_margin_pct": 4.4, "net_debt_ratio": 2.3,
        "turnaround_plan_quantified": True}
Q2 = {"identical_sales_ex_fuel_pct": -0.8, "adj_ebitda_margin_pct": 4.1, "net_debt_ratio": 2.42,
      "turnaround_plan_quantified": False}


def _synthetic(*quarters):
    """SYNTHETIC test fixture, not a model response: bypasses the guard on purpose to reach states
    one real release cannot produce (INITIATE needs two quarters)."""
    return A.AIResult("REPLAY", model="synthetic-fixture", called_at="n/a",
                      facts=[A.VerifiedFacts(q, period="synthetic", quotes={}) for q in quarters])


def _mix(r):
    return r["base_run"]["portfolios"]["Constrained lowest-risk mix"]["weights"]


def test_end_to_end_capstone_baseline():
    """Pinned capstone baseline: $17.89 at 7.7% WACC; 45/5/5/45 with ACI 0%; ALLOCATE; every contract passes."""
    r = E.build()
    E.check_interfaces(r)
    assert round(r["corporate"]["value"], 2) == 17.89 and r["corporate"]["wacc"] == 0.077
    w = _mix(r)
    assert [round(w[t], 2) for t in ("BIL", "IEF", "LQD", "VT", "ACI")] == [0.45, 0.05, 0.05, 0.45, 0.0]
    assert r["action"] == "ALLOCATE"


def test_contradiction_corporate_verdict_binds_the_optimizer():
    """The optimizer wants ACI (high value-gap return), but P1's rule says WATCH: ACI must stay at 0%."""
    watch = E.build(ai=_synthetic(Q2))
    assert watch["state"] == "WATCH" and _mix(watch)["ACI"] == 0.0
    assert watch["ungated"]["portfolios"]["Constrained lowest-risk mix"]["weights"]["ACI"] > 0
    init = E.build(ai=_synthetic(GOOD, GOOD))   # all initiation conditions met at $13.09
    assert init["state"] == "INITIATE" and _mix(init)["ACI"] > 0
    E.check_interfaces(watch)
    E.check_interfaces(init)


def test_shared_input_failure_one_side_drifts(monkeypatch):
    """If only the investment side picks up a new risk-free rate, the run must stop."""
    monkeypatch.setattr(M, "MARKET", dict(M.MARKET, risk_free=0.0528, DGS10=0.0528))
    with pytest.raises(E.InterfaceError, match="risk-free"):
        E.check_interfaces(E.build())


def test_shared_erp_moves_both_sides_together(monkeypatch):
    base = E.build()
    monkeypatch.setattr(M, "MARKET", dict(M.MARKET, erp=M.MARKET["erp"] + 0.01, ERP=M.MARKET["erp"] + 0.01))
    monkeypatch.setitem(C.WACC_INPUTS, "erp", M.MARKET["erp"])
    up = E.build()
    E.check_interfaces(up)
    er0, er1 = base["base_run"]["expected_returns"], up["base_run"]["expected_returns"]
    assert er1["VT"] - er0["VT"] == pytest.approx(0.01)
    assert up["corporate"]["wacc_build"]["cost_of_equity"] > base["corporate"]["wacc_build"]["cost_of_equity"]


@pytest.mark.parametrize("name", [n for n, _ in E.MUTATIONS])
def test_each_mutation_fails_on_purpose(name):
    results = dict(E.mutation_demo())
    assert results[name].startswith("Interface check failed"), results[name]


def test_aci_price_flag_writes_locked_file_only(tmp_path):
    visible, locked = tmp_path / "visible.md", tmp_path / "locked.md"
    visible.write_text("unchanged", encoding="utf-8")
    E.main(["--aci-price", str(M.MARKET["ACI_PRICE"])], visible=visible, locked=locked)  # baseline price only
    assert visible.read_text(encoding="utf-8") == "unchanged"
    assert "Locked changed-input run" in locked.read_text(encoding="utf-8")
