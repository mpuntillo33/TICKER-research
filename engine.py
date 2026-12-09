"""Capstone engine: corporate (ACI) -> interface contract -> investment (reserve) -> rule outputs.

Every number in the app and the docs comes from build(). Education only, not investment advice.

    python engine.py                    # base run -> output/visible_output.md
    python engine.py --aci-price 12.00  # one changed run -> output/locked_run.md (visible output untouched)
    python engine.py --mutation-demo    # show each interface check failing on purpose
    python engine.py --live             # call Purdue GenAI Studio, save the response, then the base run
"""
from __future__ import annotations

import copy
import math
from dataclasses import replace
from pathlib import Path

import ai_monitor as A
import corporate as C
import interface as I
import market_inputs as M
import portfolio as P

ROOT = Path(__file__).resolve().parent
VISIBLE = ROOT / "output" / "visible_output.md"
LOCKED = ROOT / "output" / "locked_run.md"


class InterfaceError(ValueError):
    """A contract between the components is broken. The run stops; nothing is reported as valid."""


def guarded_facts(ai: "A.AIResult"):
    """The only path from the AI component to corporate.trigger_state(): VerifiedFacts or nothing."""
    if ai.facts and all(isinstance(f, A.VerifiedFacts) for f in ai.facts):
        return ai.facts
    return None


def build(aci_price: float | None = None, ai: "A.AIResult | None" = None) -> dict:
    m = M.MARKET
    ai = ai or A.run("replay")
    facts = guarded_facts(ai)
    price = m["ACI_PRICE"] if aci_price is None else aci_price
    # Corporate component (P1 engine). WACC is rebuilt from the shared inputs at this price and rounded
    # to 0.1 pt, as P1 did (7.67% -> 7.7%), so the base case stays $17.89.
    wb = C.wacc_build(price)
    wacc = round(wb["wacc"], 3)
    value = C.value(replace(C.BASE, wacc=wacc))
    cases = {name: C.value(replace(d, wacc=wacc)) for name, d in C.CASES.items()}
    p1_checks = C.run(replace(C.BASE, wacc=wacc))["checks"] + C.base_year_reconciliation()
    state, state_why = C.trigger_state(facts, price)
    sleeve = I.aci_sleeve(value, price, wb["levered_beta"], state)
    # Investment component (P2 engine) with ACI as a fifth candidate sleeve.
    inp = replace(P.capstone_inputs(m), aci=sleeve)
    base_run, stress_cases = P.stress(inp)
    ungated = P.run(replace(inp, aci=dict(sleeve, cap=I.ISSUER_CAP)))  # what the optimizer wants without P1's gate
    action, reasons = P.decision(base_run, stress_cases)
    p2_old_run, p2_old_cases = P.stress(P.Inputs())                    # pinned P2 baseline, for the re-baseline note
    return {
        "market": m, "aci_price": price, "price_overridden": aci_price is not None,
        "corporate": {"risk_free": C.WACC_INPUTS["risk_free"], "erp": C.WACC_INPUTS["erp"],
                      "price_date": C.MARKET["price_date"], "wacc_build": wb, "wacc": wacc, "value": value,
                      "cases": cases, "checks": p1_checks},
        "facts": facts, "ai": ai, "ai_status": ai.line(), "state": state, "state_why": state_why, "sleeve": sleeve,
        "inputs": inp, "base_run": base_run, "cases": stress_cases, "ungated": ungated,
        "range": P.allocation_range(stress_cases), "action": action, "reasons": reasons,
        "p2_old": {"weights": p2_old_run["portfolios"]["Constrained lowest-risk mix"]["weights"],
                   "action": P.decision(p2_old_run, p2_old_cases)[0]},
    }


def check_interfaces(r: dict) -> list[str]:
    """Every cross-component contract. Raises InterfaceError listing every failure; returns passed names."""
    m, c, inp, s = r["market"], r["corporate"], r["inputs"], r["sleeve"]
    er = r["base_run"]["expected_returns"]
    checks = [
        ("Same risk-free rate on both sides (DGS10)",
         c["risk_free"] == inp.rates_overrides["DGS10"] == m["risk_free"]),
        ("Same ERP on both sides", c["erp"] == inp.equity_risk_premium == m["erp"]),
        ("Same as-of date on both sides", c["price_date"] == inp.decision_date == m["as_of"]),
        ("Same equity convention (DGS10 + beta x ERP)", inp.equity_base == "DGS10"),
        ("ACI return in decimals per year, within -50%..+100%", -0.5 < s["alpha"] < 1.0 and -0.5 < er["ACI"] < 1.0),
        ("ACI return = risk-free + beta x ERP + alpha (contract)",
         math.isclose(er["ACI"], m["risk_free"] + s["beta"] * m["erp"] + s["alpha"] - inp.extra_cost, abs_tol=1e-12)),
        ("ACI cost of equity matches corporate.py",
         math.isclose(c["wacc_build"]["cost_of_equity"], m["risk_free"] + s["beta"] * m["erp"], abs_tol=1e-12)),
        ("ACI cap is 0 unless state is INITIATE, never above 8%",
         s["cap"] == (I.ISSUER_CAP if r["state"] == "INITIATE" else 0.0) and s["cap"] <= P.MANDATE["issuer_limit"]),
        ("Every mix holds ACI at or below its cap and sums to 100%",
         all(w.get("ACI", 0.0) <= s["cap"] + 1e-12 and math.isclose(sum(w.values()), 1.0)
             for w in [c_["weights"] for c_ in r["cases"] if c_["feasible"]])),
        ("Corporate checks all pass (P1 engine)", all(ok for _, ok, _ in c["checks"])),
        ("Trigger facts reached the corporate rule only through the AI guard",
         (r["facts"] is None and r["state"] == "UNVERIFIED")
         or (bool(r["facts"]) and all(isinstance(f, A.VerifiedFacts) for f in r["facts"]))),
    ]
    failed = [n for n, ok in checks if not ok]
    if failed:
        raise InterfaceError("Interface check failed: " + "; ".join(failed))
    return [n for n, _ in checks]


# Each mutation breaks one contract on a copy of a good result; check_interfaces must refuse it.
MUTATIONS = [
    ("Corporate side keeps the old P2 risk-free rate (5.28%)",
     lambda r: r["corporate"].update(risk_free=0.0528)),
    ("Investment side keeps the old P2 decision date (2026-10-05)",
     lambda r: setattr(r["inputs"], "decision_date", "2026-10-05")),
    ("Value-gap alpha passed in percent, not decimals",
     lambda r: r["sleeve"].update(alpha=r["sleeve"]["alpha"] * 100)),
    ("ACI cap opened while the corporate state is not INITIATE",
     lambda r: r["sleeve"].update(cap=I.ISSUER_CAP, state="WATCH")),
    ("A stress mix holds ACI above its cap",
     lambda r: r["cases"][1]["weights"].update(ACI=0.05, VT=r["cases"][1]["weights"]["VT"] - 0.05)),
    ("Investment side adds the ERP to the T-bill again (P2 convention)",
     lambda r: setattr(r["inputs"], "equity_base", "DGS3MO")),
]


def mutation_demo(r: dict | None = None) -> list[tuple[str, str]]:
    r = r or build()
    out = []
    for name, mutate in MUTATIONS:
        bad = copy.deepcopy(r)
        mutate(bad)
        try:
            check_interfaces(bad)
            out.append((name, "NOT CAUGHT"))
        except InterfaceError as e:
            out.append((name, str(e)))
    return out


# ---------- visible output ----------

def pct(x, d=2):
    return "n/a" if x is None else f"{x * 100:.{d}f}%"


def report(r: dict) -> str:
    passed = check_interfaces(r)
    m, c, s, br, lin = r["market"], r["corporate"], r["sleeve"], r["base_run"], r["market"]["lineage"]
    best = br["portfolios"]["Constrained lowest-risk mix"]
    title = "Locked changed-input run" if r["price_overridden"] else "Capstone visible output"
    L = [
        f"# {title}: integrated ACI + reserve system",
        "",
        "**AI use:** Built with Claude (Anthropic, Claude Opus 5.5), which helped write the code and drafts. "
        "The in-system AI call (trigger extraction) uses Purdue GenAI Studio; its status is below. "
        "The analysis and the decision are Max Puntillo's. **Education only, not investment advice.**",
        "",
    ]
    if r["price_overridden"]:
        L += [f"**Changed input:** ACI price ${m['ACI_PRICE']:.2f} (2026-10-16 close) -> **${r['aci_price']:.2f}** "
              "for this run only. Baseline: `output/visible_output.md`.", ""]
    L += [
        "## As-of dates",
        "",
        f"- Market inputs frozen as known on **{m['as_of']}**.",
        f"- Risk-free rate (DGS10) {pct(m['risk_free'])}: observation {lin['DGS10']['observation_date']}, "
        f"known {lin['DGS10']['as_known_on']}.",
        f"- ACI price ${m['ACI_PRICE']:.2f}: {lin['ACI_PRICE']['observation_date']} close"
        + (f" (this run uses ${r['aci_price']:.2f})." if r["price_overridden"] else "."),
        f"- T-bill (DGS3MO) {pct(m['DGS3MO'])}: observation {lin['DGS3MO']['observation_date']}, known "
        f"{lin['DGS3MO']['as_known_on']}. Baa {pct(m['BAA'])}: {lin['BAA']['observation_date'][:7]} monthly. "
        f"ERP {pct(m['erp'])}: Damodaran implied, over DGS10, {lin['ERP']['observation_date'][:7]}.",
        "- ACI fundamentals: FY2025 10-K, Q1 FY2026 10-Q, Q2 FY2026 earnings release (8-K, 2026-10-13); "
        "bridge balance sheet 2026-09-12.",
        "- Price history for risk: monthly adjusted closes "
        f"{br['price_months'][0]} to {br['price_months'][1]}, {r['inputs'].window_months} months.",
        "",
        "**Named limitation: stale inputs.** Market inputs are frozen at 2026-10-16 and were not refreshed for the "
        "submission date (2026-12-10). Rates, ACI's price and ACI's filings may have moved since. Re-run on current "
        "values before any money moves.",
        "",
        "## Corporate component: ACI (Project 1 engine)",
        "",
        "| Item | Value |",
        "|---|---:|",
        f"| Levered beta (0.85 unlevered, relevered at market D/E) | {c['wacc_build']['levered_beta']:.2f} |",
        f"| Cost of equity = DGS10 + beta x ERP | {pct(c['wacc_build']['cost_of_equity'])} |",
        f"| WACC (built {pct(c['wacc_build']['wacc'])}, rounded to 0.1 pt as in P1) | {pct(c['wacc'], 1)} |",
        f"| DCF value per share, base | ${c['value']:.2f} |",
    ]
    L += [f"| Case: {k} | ${v:.2f} |" for k, v in c["cases"].items()]
    L += [
        f"| ACI price used | ${r['aci_price']:.2f} |",
        f"| P1 engine checks | {sum(ok for _, ok, _ in c['checks'])} of {len(c['checks'])} pass |",
        "",
        "## AI component and corporate state",
        "",
        f"- AI status: {r['ai_status']}",
    ]
    L.append(f"- Source: `{A.SOURCE.relative_to(ROOT).as_posix()}` (ACI Q2 FY2026 earnings release, 8-K, "
             f"2026-10-13); prompt: `{A.PROMPT.relative_to(ROOT).as_posix()}`; saved response: "
             f"`{A.SAVED.relative_to(ROOT).as_posix()}`.")
    if r["facts"]:
        f = r["facts"][0]
        L += ["", f"Verified facts ({f['period']}), each with its verbatim quote from the release:", "",
              "| Field | Value | Quote |", "|---|---:|---|"]
        for label, key, v in (
                ("Net sales and other revenue ($m)", "net_sales_m", f"{f['net_sales_m']:,.1f}"),
                ("Identical sales ex-fuel", "identical_sales_ex_fuel_pct", f"{f['identical_sales_ex_fuel_pct']:+.1f}%"),
                ("Adjusted EBITDA ($m)", "adj_ebitda_m", f"{f['adj_ebitda_m']:,.1f}"),
                ("Adjusted EBITDA margin", "adj_ebitda_margin_pct", f"{f['adj_ebitda_margin_pct']:.1f}%"),
                ("Net debt ratio", "net_debt_ratio", f"{f['net_debt_ratio']:.2f}"),
                ("Guidance status", "guidance_status", f["guidance_status"])):
            L.append(f"| {label} | {v} | \"{A.norm(f['quotes'][key]).replace('|', '/')}\" |")
        L += ["", "- Turnaround plan quantifies cost savings: no (analyst fact, not extracted: the plan is due by "
              "the Q4 FY2026 call)."]
    L += [f"- Corporate state (P1 trigger rule): **{r['state']}**"] + [f"  - {w}" for w in r["state_why"]]
    L += [
        "",
        "## Interface: what crosses from ACI to the reserve portfolio",
        "",
        f"- Value-gap alpha = (value / price)^(1/{I.HORIZON_YEARS}) - 1 = (${s['value']:.2f} / ${s['price']:.2f})"
        f"^(1/{I.HORIZON_YEARS}) - 1 = **{pct(s['alpha'])}** a year.",
        f"- ACI expected return = DGS10 {pct(m['risk_free'])} + {s['beta']:.2f} x ERP {pct(m['erp'])} + alpha "
        f"{pct(s['alpha'])} = **{pct(br['expected_returns']['ACI'])}**.",
        f"- ACI risk = beta x VT + idiosyncratic {pct(s['idio_vol'], 0)} (analyst assumption) = volatility "
        f"{pct(br['volatility']['ACI'])}.",
        f"- ACI weight cap: **{pct(s['cap'], 0)}** (8% issuer limit only if state is INITIATE; the 5-point grid "
        "makes the effective maximum 5%).",
    ]
    ug = r["ungated"]["portfolios"]["Constrained lowest-risk mix"]
    if ug and ug["weights"].get("ACI", 0) > 0 and s["cap"] == 0:
        L.append(f"- **Contradiction caught:** without the corporate gate the optimizer would hold ACI at "
                 f"{pct(ug['weights']['ACI'], 0)} ({P.fmt_w(ug['weights'])}); the corporate state is "
                 f"{r['state']}, so ACI is held at 0%.")
    L += ["", "## Investment component: reserve portfolio (Project 2 engine)", "",
          "| Sleeve | Expected return | Volatility |", "|---|---:|---:|"]
    for t in best["weights"] if best else br["expected_returns"]:
        L.append(f"| {t} | {pct(br['expected_returns'][t])} | {pct(br['volatility'][t])} |")
    L += ["", "| Portfolio | Weights | Return | Volatility | Worst 12 mo | Verdict |", "|---|---|---:|---:|---:|---|"]
    for name, p in br["portfolios"].items():
        if p is None:
            L.append(f"| {name} | none feasible | | | | FAIL |")
            continue
        v = "PASS" if p["passes"] else "FAIL: " + ", ".join(p["failed"])
        L.append(f"| {name} | {P.fmt_w(p['weights'])} | {pct(p['return'])} | {pct(p['volatility'])} | "
                 f"{pct(p['worst_12m'], 1)} | {v} |")
    L += ["", "Stress run (each case changes one input):", "",
          "| Case | Constrained mix | Return | Volatility | Largest weight move |", "|---|---|---:|---:|---:|"]
    for cs in r["cases"]:
        mix = P.fmt_w(cs["weights"]) if cs["feasible"] else "NO FEASIBLE MIX"
        sw = "" if cs["swing"] is None else f"{cs['swing'] * 100:.0f} pts"
        L.append(f"| {cs['case']} | {mix} | {pct(cs['return'])} | {pct(cs['volatility'])} | {sw} |")
    if r["range"]:
        L += ["", "Allocation range (min to max across feasible stress cases): "
              + "; ".join(f"{t} {lo * 100:.0f}-{hi * 100:.0f}%" for t, (lo, hi) in r["range"].items())]
    L += [
        "",
        "**Re-baselined from Project 2.** P2 (as known 2026-10-05; equity = T-bill + 4.00% ERP) gave "
        f"{P.fmt_w(r['p2_old']['weights'])}, rule output {r['p2_old']['action']}. The capstone uses one risk-free "
        f"rate, ERP and as-of date for both components (equity = DGS10 + ERP, as known {m['as_of']}), which gives "
        f"{P.fmt_w(best['weights']) if best else 'no feasible mix'}, rule output {r['action']}. Why: VT now rides "
        "on DGS10, not the T-bill, so the T-bill stress no longer moves equity. The old inputs and result are kept "
        "as a pinned test.",
        "",
        "## Interface checks",
        "",
    ]
    L += [f"- PASS {n}" for n in passed]
    L += [
        "",
        "## Rule outputs (mechanical; the two-part recommendation is the analyst's, in docs/decision-memo.md)",
        "",
        f"- Reserve portfolio decision rule: **{r['action']}**",
    ]
    L += [f"  - {x}" for x in r["reasons"]] or ["  - No stop condition fired."]
    L += [f"- ACI corporate state: **{r['state']}**; ACI weight {pct(best['weights'].get('ACI', 0) if best else 0, 0)}."]
    return "\n".join(L) + "\n"


def main(argv=None, visible=None, locked=None):
    import argparse
    ap = argparse.ArgumentParser(description="Capstone engine (education only, not investment advice).")
    ap.add_argument("--aci-price", type=float, help="Override ACI's price (USD per share) for one run; "
                    "writes output/locked_run.md and leaves output/visible_output.md unchanged")
    ap.add_argument("--mutation-demo", action="store_true", help="Show each interface check failing on purpose")
    ap.add_argument("--live", action="store_true", help="Call Purdue GenAI Studio (key from .env), save the "
                    "response to data/, then write the base run")
    a = ap.parse_args(argv)
    if a.mutation_demo:
        for name, msg in mutation_demo():
            print(f"- {name}\n    -> {msg}")
        return None
    out = Path(locked or LOCKED) if a.aci_price is not None else Path(visible or VISIBLE)
    if a.live and a.aci_price is not None:
        ap.error("--live is for the base run only; the locked run replays the saved response.")
    text = report(build(aci_price=a.aci_price, ai=A.run("live") if a.live else None))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"Written to {out}")
    return out


if __name__ == "__main__":
    main()
