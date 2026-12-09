"""Interface contract (interface.py) and P1 triggers as code (corporate.trigger_state)."""
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import corporate as C  # noqa: E402
import interface as I  # noqa: E402
import portfolio as P  # noqa: E402

# Q2 FY2026 facts as recorded in P1 (p1-final docs/decision-memo.md); known answer for the trigger rule.
Q2 = {"identical_sales_ex_fuel_pct": -0.8, "adj_ebitda_margin_pct": 4.1, "net_debt_ratio": 2.42,
      "turnaround_plan_quantified": False}
GOOD = {"identical_sales_ex_fuel_pct": 0.5, "adj_ebitda_margin_pct": 4.4, "net_debt_ratio": 2.3,
        "turnaround_plan_quantified": True}


def test_alpha_is_zero_when_price_equals_value():
    assert I.aci_sleeve(10.0, 10.0, 1.5, "WATCH")["alpha"] == 0.0


def test_alpha_known_answer_value_double_price():
    # value = 2 x price closes over 5 years: 2 ** (1/5) - 1 = 14.87% a year
    assert I.aci_sleeve(20.0, 10.0, 1.5, "WATCH")["alpha"] == pytest.approx(2 ** 0.2 - 1)


@pytest.mark.parametrize("state,cap", [("INITIATE", 0.08), ("WATCH", 0.0),
                                       ("DO_NOT_INITIATE", 0.0), ("UNVERIFIED", 0.0)])
def test_cap_is_zero_unless_initiate_and_never_above_issuer_limit(state, cap):
    s = I.aci_sleeve(17.89, 13.09, 1.78, state)
    assert s["cap"] == cap and s["cap"] <= P.MANDATE["issuer_limit"]


@pytest.mark.parametrize("value,price,beta", [(17.89, 0, 1.78), (-1, 13.09, 1.78), (17.89, 13.09, 178)])
def test_contract_rejects_bad_units_or_signs(value, price, beta):
    with pytest.raises(ValueError):
        I.aci_sleeve(value, price, beta, "WATCH")


def test_trigger_known_answer_p1_q2_facts_is_watch():
    state, why = C.trigger_state([Q2], 13.09)
    assert state == "WATCH"
    assert any("Turnaround plan" in r for r in why)


@pytest.mark.parametrize("field,value", [("identical_sales_ex_fuel_pct", -1.1),
                                         ("adj_ebitda_margin_pct", 3.9), ("net_debt_ratio", 2.80)])
def test_each_do_not_initiate_trigger_fires(field, value):
    assert C.trigger_state([dict(Q2, **{field: value})], 13.09)[0] == "DO_NOT_INITIATE"


def test_initiate_needs_every_condition():
    assert C.trigger_state([GOOD, GOOD], 15.0)[0] == "INITIATE"
    assert C.trigger_state([GOOD], 15.0)[0] == "WATCH"                       # one quarter only
    assert C.trigger_state([GOOD, GOOD], 15.01)[0] == "WATCH"                # price rule
    assert C.trigger_state([dict(GOOD, turnaround_plan_quantified=False), GOOD], 15.0)[0] == "WATCH"


def test_no_facts_is_unverified():
    assert C.trigger_state(None, 13.09)[0] == "UNVERIFIED"
    assert C.trigger_state([], 13.09)[0] == "UNVERIFIED"


def test_aci_risk_single_index_model():
    sleeve = I.aci_sleeve(17.89, 13.09, 1.78, "INITIATE")
    r = P.run(P.capstone_inputs().__class__(**{**vars(P.capstone_inputs()), "aci": sleeve}))
    vol, corr = r["volatility"], r["correlations"]
    assert vol["ACI"] == pytest.approx(math.sqrt((1.78 * vol["VT"]) ** 2 + I.IDIO_VOL ** 2))
    for t in P.TICKERS:
        assert corr["ACI"][t] == pytest.approx(corr[t]["ACI"])
        assert -1 <= corr["ACI"][t] <= 1


def test_zero_cap_reproduces_four_sleeve_mix():
    base = P.capstone_inputs()
    four = P.run(base)["portfolios"]["Constrained lowest-risk mix"]["weights"]
    sleeve = I.aci_sleeve(17.89, 13.09, 1.78, "WATCH")
    five = P.run(base.__class__(**{**vars(base), "aci": sleeve}))["portfolios"]["Constrained lowest-risk mix"]["weights"]
    assert five["ACI"] == 0.0
    assert all(five[t] == pytest.approx(four[t]) for t in P.TICKERS)
