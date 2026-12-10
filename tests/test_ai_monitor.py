"""AI component guard tests. Every fixture here is SYNTHETIC (made up for testing), not an ACI document
and not a model response. The real saved response is tested only through replay of data/ files."""
import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ai_monitor as A  # noqa: E402
import engine as E  # noqa: E402

SYNTHETIC_SOURCE = """SYNTHETIC TEST FIXTURE - not an ACI document.
Second Quarter Fiscal 2099 Highlights
Net sales and other revenue was $19,000.0 million compared to $17,000.0 million in the prior-year quarter.
Identical sales excluding fuel decreased 0.8%.
Adjusted EBITDA was $779.0 million, or 4.1% of net sales and other revenue.
The Company's net debt ratio was 2.42 as of the end of the quarter.
The Company is no longer providing an outlook for fiscal 2099.
"""
SYNTHETIC_EXTRACTION = {
    "period": "Q2 FY2099 (synthetic)",
    "net_sales_m": {"value": 19000.0, "quote": "Net sales and other revenue was $19,000.0 million"},
    "identical_sales_ex_fuel_pct": {"value": -0.8, "quote": "Identical sales excluding fuel decreased 0.8%."},
    "adj_ebitda_m": {"value": 779.0, "quote": "Adjusted EBITDA was $779.0 million"},
    "adj_ebitda_margin_pct": {"value": 4.1, "quote": "or 4.1% of net sales and other revenue"},
    "net_debt_ratio": {"value": 2.42, "quote": "The Company's net debt ratio was 2.42"},
    "guidance_status": {"value": "withdrawn", "quote": "The Company is no longer providing an outlook for fiscal 2099."},
}


def _ex(**changes):
    x = copy.deepcopy(SYNTHETIC_EXTRACTION)
    for k, v in changes.items():
        x[k] = v
    return x


def _failures(x, source=SYNTHETIC_SOURCE):
    facts, failures = A.validate_extraction(x, source)
    assert facts is None
    return failures


def test_valid_synthetic_extraction_passes():
    facts, failures = A.validate_extraction(SYNTHETIC_EXTRACTION, SYNTHETIC_SOURCE)
    assert failures == [] and isinstance(facts, A.VerifiedFacts)
    assert facts["identical_sales_ex_fuel_pct"] == -0.8 and facts["net_debt_ratio"] == 2.42


def test_quote_survives_whitespace_and_unicode_differences():
    x = _ex(identical_sales_ex_fuel_pct={"value": -0.8, "quote": "Identical sales  excluding\nfuel decreased 0.8%."})
    assert A.validate_extraction(x, SYNTHETIC_SOURCE)[1] == []


# ---- one negative test per check ----

def test_null_response():
    assert _failures(None) == ["Null response"]


@pytest.mark.parametrize("bad", [
    _ex(adj_ebitda_m=None),                                              # field missing
    _ex(net_debt_ratio={"value": "2.42", "quote": "The Company's net debt ratio was 2.42"}),  # text, not a number
    ["not", "an", "object"],
])
def test_bad_schema(bad):
    assert all(f.startswith("Schema") for f in _failures(bad))


def test_fabricated_quote():
    x = _ex(net_debt_ratio={"value": 2.42, "quote": "Net leverage improved to 2.42 times."})
    assert _failures(x) == ["Quote not in source: net_debt_ratio"]


def test_value_not_in_its_quote():
    x = _ex(adj_ebitda_m={"value": 784.0, "quote": "Adjusted EBITDA was $779.0 million"})
    assert any(f.startswith("Value not in its quote: adj_ebitda_m") for f in _failures(x))


def test_sign_flip():
    x = _ex(identical_sales_ex_fuel_pct={"value": 0.8, "quote": "Identical sales excluding fuel decreased 0.8%."})
    assert _failures(x) == ["Sign: identical_sales_ex_fuel_pct is positive but its quote says decrease"]


def test_level_whose_quote_says_decreased_passes():
    """Levels are not sign-checked: 'decreased 0.1% to $19,000.0 million' describes the change, not the level."""
    src = SYNTHETIC_SOURCE + "Net sales and other revenue decreased 0.1% to $19,000.0 million for the quarter.\n"
    x = _ex(net_sales_m={"value": 19000.0, "quote": "Net sales and other revenue decreased 0.1% to $19,000.0 million"})
    assert A.validate_extraction(x, src)[1] == []


def test_positive_identical_sales_with_decreased_fails():
    x = _ex(identical_sales_ex_fuel_pct={"value": 0.8, "quote": "Identical sales excluding fuel decreased 0.8%."})
    assert _failures(x) == ["Sign: identical_sales_ex_fuel_pct is positive but its quote says decrease"]


def test_negative_identical_sales_with_decreased_passes():
    x = _ex(identical_sales_ex_fuel_pct={"value": -0.8, "quote": "Identical sales excluding fuel decreased 0.8%."})
    assert A.validate_extraction(x, SYNTHETIC_SOURCE)[1] == []


def test_saved_run1_response_now_validates():
    """Real data: the first live response (rejected by the old, cruder sign rule) replayed against the real release."""
    run1 = A.ROOT / "data" / "ai_response_aci_q2fy2026_run1_rejected.json"
    r = A.run("replay", run1, A.SOURCE)
    assert r.status == "REPLAY", r.failures
    f = r.facts[0]
    assert (f["net_sales_m"], f["identical_sales_ex_fuel_pct"], f["adj_ebitda_m"], f["adj_ebitda_margin_pct"],
            f["net_debt_ratio"], f["guidance_status"]) == (18894.7, -0.8, 784.0, 4.1, 2.42, "withdrawn")


def test_out_of_bounds_value():
    src = SYNTHETIC_SOURCE + "The Company's net debt ratio was 24.2 under the old definition.\n"
    x = _ex(net_debt_ratio={"value": 24.2, "quote": "The Company's net debt ratio was 24.2"})
    assert _failures(x, src) == ["Out of bounds: net_debt_ratio = 24.2 (allowed 0 to 10)"]


def test_wrong_margin_prior_year_sales():
    x = _ex(net_sales_m={"value": 17000.0, "quote": "compared to $17,000.0 million in the prior-year quarter"})
    f = _failures(x)
    assert len(f) == 1 and f[0].startswith("Margin check")


def test_guidance_not_in_fixed_list():
    x = _ex(guidance_status={"value": "suspended",
                             "quote": "The Company is no longer providing an outlook for fiscal 2099."})
    assert _failures(x) == ["Guidance status not in fixed list: 'suspended'"]


def test_model_reply_not_json_or_fenced():
    assert A.parse_content("I think the margin was 4.1%") == "not JSON"
    assert A.parse_content(None) is None and A.parse_content("  ") is None
    assert A.parse_content("```json\n{\"a\": 1}\n```") == {"a": 1}


# ---- replay mode and the engine path ----

def _saved(tmp_path, extraction, source=SYNTHETIC_SOURCE, content=None):
    src = tmp_path / "source.txt"
    src.write_text(source, encoding="utf-8")
    saved = tmp_path / "saved.json"
    saved.write_text(json.dumps({
        "called_at": "synthetic", "model": "synthetic-fixture",
        "source_sha256_normalized": A.source_hash(source),
        "content": content if content is not None else json.dumps(extraction)}), encoding="utf-8")
    return saved, src


def test_replay_runs_the_same_guard(tmp_path):
    saved, src = _saved(tmp_path, SYNTHETIC_EXTRACTION)
    r = A.run("replay", saved, src)
    assert r.status == "REPLAY" and isinstance(r.facts[0], A.VerifiedFacts)
    bad_saved, bad_src = _saved(tmp_path, _ex(net_debt_ratio={"value": 2.42, "quote": "made up 2.42"}))
    assert A.run("replay", bad_saved, bad_src).status == "UNVERIFIED"


def test_replay_refuses_a_response_made_from_another_source(tmp_path):
    saved, src = _saved(tmp_path, SYNTHETIC_EXTRACTION)
    src.write_text(SYNTHETIC_SOURCE + "edited\n", encoding="utf-8")
    r = A.run("replay", saved, src)
    assert r.status == "UNVERIFIED" and "different source" in r.failures[0]


def test_replay_survives_line_ending_change(tmp_path):
    saved, src = _saved(tmp_path, SYNTHETIC_EXTRACTION)
    src.write_bytes(SYNTHETIC_SOURCE.replace("\n", "\r\n").encode("utf-8"))
    assert A.run("replay", saved, src).status == "REPLAY"


def test_missing_saved_response_or_source_is_unverified(tmp_path):
    assert A.run("replay", tmp_path / "none.json", tmp_path / "none.txt").status == "UNVERIFIED"
    src = tmp_path / "s.txt"
    src.write_text(SYNTHETIC_SOURCE, encoding="utf-8")
    assert A.run("replay", tmp_path / "none.json", src).status == "UNVERIFIED"


def test_flip_a_changed_extraction_changes_the_state(tmp_path):
    """Load-bearing: the same engine, two extractions that each pass the guard, two different states."""
    saved, src = _saved(tmp_path, SYNTHETIC_EXTRACTION)
    assert E.build(ai=A.run("replay", saved, src))["state"] == "WATCH"
    worse_src = SYNTHETIC_SOURCE.replace("decreased 0.8%", "decreased 1.2%")
    worse = _ex(identical_sales_ex_fuel_pct={"value": -1.2, "quote": "Identical sales excluding fuel decreased 1.2%."})
    (tmp_path / "w").mkdir()
    saved2, src2 = _saved(tmp_path / "w", worse, worse_src)
    r = E.build(ai=A.run("replay", saved2, src2))
    assert r["state"] == "DO_NOT_INITIATE"
    E.check_interfaces(r)


@pytest.mark.parametrize("bad", [
    None,
    _ex(net_debt_ratio={"value": 2.42, "quote": "Net leverage improved to 2.42 times."}),
    _ex(net_sales_m={"value": 17000.0, "quote": "compared to $17,000.0 million in the prior-year quarter"}),
])
def test_any_guard_failure_forces_unverified_and_aci_zero(tmp_path, bad):
    saved, src = _saved(tmp_path, bad, content="" if bad is None else None)
    r = E.build(ai=A.run("replay", saved, src))
    assert r["state"] == "UNVERIFIED" and r["facts"] is None
    assert r["base_run"]["portfolios"]["Constrained lowest-risk mix"]["weights"]["ACI"] == 0.0
    E.check_interfaces(r)


def test_engine_ignores_facts_that_did_not_pass_the_guard():
    """A plain dict (not VerifiedFacts) handed to the engine never reaches the trigger rule."""
    raw = A.AIResult("REPLAY", model="synthetic-fixture", facts=[{"identical_sales_ex_fuel_pct": -5.0,
                     "adj_ebitda_margin_pct": 1.0, "net_debt_ratio": 9.0, "turnaround_plan_quantified": False}])
    assert E.build(ai=raw)["state"] == "UNVERIFIED"
