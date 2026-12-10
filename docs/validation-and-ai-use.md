# Validation and AI-Use Record: Integrated ACI + Reserve Portfolio System

**AI use:** I used Claude (Anthropic, Claude Opus 5.5) to help write the code, tests and first drafts of this record, and Purdue GenAI Studio (model `gpt-oss:120b`) inside the system to read ACI's Q2 FY2026 earnings release. The analysis and the decision are mine (Max Puntillo).
**Education only, not investment advice.**

Numbers are frozen at tag `capstone-rc1` and trace to [output/visible_output.md](../output/visible_output.md) unless marked otherwise.

## 1. Data ledger

| Input | Value | Source | Observation / as known |
|---|---|---|---|
| Risk-free rate (DGS10) | 5.10% | FRED DGS10 | obs 2026-10-15, known 2026-10-16 |
| T-bill (DGS3MO) | 4.28% | FRED DGS3MO, hand-checked by me on FRED | obs 2026-10-15, known 2026-10-16 |
| Baa yield | 6.47% | FRED/ALFRED BAA, September 2026 monthly | latest month known on 2026-10-16 |
| Equity risk premium | 4.14% | Damodaran implied ERP over DGS10 | 2026-09 |
| ACI price | $13.09 | 2026-10-16 close | 2026-10-16 |
| ACI fundamentals | FY2025 10-K, Q1 FY2026 10-Q, Q2 FY2026 release | SEC EDGAR | bridge balance sheet 2026-09-12 |
| ACI trigger facts | see section 8 | Q2 FY2026 earnings release, 8-K Ex. 99.1, saved as `data/aci_q2fy2026_release.txt` | release dated 2026-10-13 |
| ETF prices (BIL, IEF, LQD, VT) | monthly adjusted closes | Yahoo Finance | 2021-10-01 to 2026-09-01, 59 monthly returns |

All market inputs are in one file, `data/market_as_known.csv`, read by `market_inputs.py`. A value not yet published on the as-of date is refused.

**Named limitation: stale inputs.** Market inputs are frozen at 2026-10-16 and were not refreshed for the submission date (2026-12-10).

## 2. Conventions (one definition each)

- Risk-free rate = DGS10. The ERP is measured over the same bond.
- Equity expected return = DGS10 + beta x ERP, on both sides: VT (beta 1) in the portfolio, and ACI's cost of equity (beta 1.78) in the DCF.
- ACI's return in the portfolio = cost of equity + value-gap alpha, where alpha = (value / price)^(1/5) - 1.
- ACI's cap = 0% unless the corporate state is INITIATE; never above the 8% issuer limit (5% on the 5-point grid).
- Returns are annual decimals; money is USD millions except per-share values; one as-of date, 2026-10-16.
- WACC is rebuilt from the shared inputs (7.67%) and rounded to 0.1 pt (7.7%), as in Project 1.

## 3. Validation register

| Claim | Test (file) | Result |
|---|---|---|
| The ported P1 engine is unchanged | Known answer $17.89 and a full match to P1's committed output (`tests/test_corporate.py`) | Pass |
| The ported P2 engine is unchanged | P2 known answer BIL 35% / IEF 5% / LQD 0% / VT 60%, PILOT, kept as a pinned fixture (`tests/test_portfolio.py`) | Pass |
| Both components read one set of market inputs | `tests/test_market_inputs.py` | Pass |
| The contract and P1's trigger rule behave as written | `tests/test_interface.py` | Pass |
| Capstone baseline | $17.89 at 7.7% WACC; BIL 45% / IEF 5% / LQD 5% / VT 45% / ACI 0%; ALLOCATE (`tests/test_integration.py`) | Pass |
| The AI guard rejects bad output | One negative test per check (`tests/test_ai_monitor.py`) | Pass |
| P1 engine checks inside the capstone run | Balance sheet, cash tie, bridge, terminal share and others | 12 of 12 pass |
| Every cross-component contract | `engine.check_interfaces()`, listed in the visible output | 11 of 11 PASS |

[MAX DECIDES: paste the `pytest -q` pass count from your cold run here]

## 4. Cross-component test

**Contradiction between the components.** On return alone the optimizer wants ACI at 5% (BIL 55% / IEF 5% / LQD 5% / VT 30% / ACI 5%), because ACI's expected return is 18.91%. The corporate trigger rule says WATCH, so the cap is 0% and the chosen mix holds ACI at 0%. Test: `test_contradiction_corporate_verdict_binds_the_optimizer`.

**Failure of a shared input.** Before the repair, the two components disagreed on the same inputs. The evidence was committed before the fix (commit `1a11e7e`, [docs/evidence/interface-mismatch-before.md](evidence/interface-mismatch-before.md)). The repair is `market_inputs.py` (commit `7f08a7f`). If only one side picks up a new risk-free rate, the run now stops (`test_shared_input_failure_one_side_drifts`).

**Mutation demos (each fails on purpose).** `python engine.py --mutation-demo` breaks one contract at a time on a copy of a good result. Each one is refused by an interface check:
- old P2 risk-free rate on the corporate side
- old P2 decision date
- alpha passed in percent
- cap opened without INITIATE
- a stress mix above the cap
- ERP added to the T-bill again

## 5. Interface audit

| Interface | Expected contract | Actual | Repair or qualification |
|---|---|---|---|
| Risk-free rate | One value for both sides | Differed before the repair (section 4) | `market_inputs.py`; interface check |
| ERP base rate | ERP added to the bond it was measured over | P2 added it to the T-bill | Equity = DGS10 + beta x ERP on both sides |
| As-of date | One date | P1 used 2026-10-16, P2 used 2026-10-05 | One date, 2026-10-16; stale versus submission (named limitation) |
| Units | Decimals per year | Checked | Interface check refuses alpha in percent |
| Entity and period | ACI, Q2 FY2026 | AI quotes must appear in the saved release | Guard: verbatim-quote check |
| ACI weight | 0% unless INITIATE | Checked in every stress mix | Interface check |

## 6. Stress and sensitivity

The stress table, the allocation range (BIL 35-60%; IEF 0-5%; LQD 0-5%; VT 40-60%; ACI 0-0%) and the decision rule are in the visible output. The largest single-input move is 15 points (equity premium -1 pt, equity premium +1 pt, and historical average returns), below the 25-point stop condition.

## 7. Failure budget (exactly three slots)

| Priority | Failure mode | Evidence / uncertainty | Decision impact | Decisive test | Response / owner |
|---:|---|---|---|---|---|
| 1 | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] |
| 2 | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] |
| 3 | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] | [MAX DECIDES] |

## 8. AI component (load-bearing)

- **Where:** `ai_monitor.py`, `extract_triggers()` (the live call) and `validate_extraction()` (the guard). The prompt is `prompts/aci_trigger_extraction.md`.
- **What it does that code cannot:** it reads the earnings release (prose plus tables) and returns identical sales ex-fuel, net sales, adjusted EBITDA, margin, net debt ratio and guidance status, each with a verbatim quote.
- **Route:** Purdue GenAI Studio API, model `gpt-oss:120b`, temperature 0, called 2026-12-09T18:39:45+00:00. The raw response is saved as `data/ai_response_aci_q2fy2026.json`. The app replays it through the same guard, so no key is needed.
- **Guard checks:** null response; schema; each quote appears verbatim in the release; each value appears inside its own quote; sign, for change fields only; bounds; margin recomputed from EBITDA / net sales; guidance status from a fixed list. Any failure gives UNVERIFIED and holds ACI at 0%.
- **Load-bearing:** trigger values reach the corporate rule only as guard-verified facts (interface check: "Trigger facts reached the corporate rule only through the AI guard"). A changed extraction changes the state (`test_flip_a_changed_extraction_changes_the_state`).
- **Verified facts used** (Q2 FY2026):

| Field | Value | Quote from the release |
|---|---:|---|
| Net sales and other revenue ($m) | 18,894.7 | "Net sales and other revenue decreased 0.1% to $18,894.7 million for the 12 weeks ended September 12, 2026" |
| Identical sales ex-fuel | -0.8% | "Identical sales decreased 0.8%" |
| Adjusted EBITDA ($m) | 784.0 | "Adjusted EBITDA of $784 million" |
| Adjusted EBITDA margin | 4.1% | "Adjusted EBITDA was $784.0 million, or 4.1% of Net sales and other revenue" |
| Net debt ratio | 2.42 | "Total Net debt ratio 2.42" |
| Guidance status | withdrawn | "the Company is no longer providing a fiscal 2026 outlook" |

## 9. Documented event: the guard repair

1. **The guard rejected the first live response (run1).** The live call returned the facts above. The guard marked it UNVERIFIED with one failure: "Sign: net_sales_m is positive but its quote says decrease". ACI was held at 0%. The response was preserved unchanged as `data/ai_response_aci_q2fy2026_run1_rejected.json` (commit `1273b6e`).
2. **I found the sign rule had fired on a dollar level.** The net_sales_m value, $18,894.7 million, and its quote both match line 22 of the release, and the income statement shows the same figure. The word "decreased" in the quote describes the 0.1% change, not the level. The rule failed any positive value whose quote contained "decrease" or "decline", whichever number the word referred to.
3. **The rule was narrowed.** The sign check now applies only to change fields (identical sales ex-fuel), not to levels (net sales, adjusted EBITDA, margin, net debt ratio). Every other check is unchanged. A negative level is still caught by bounds. New tests: a level whose quote says "decreased" passes; positive identical sales with "decreased" fails; negative identical sales with "decreased" passes; the saved run1 response validates (commit `13b018c`).
4. **The same response then passed.** No new live call was made and the saved response was not edited. Replaying it through the narrowed guard gives status REPLAY with the facts in section 8, and the corporate state WATCH (commit `825fed9`).

## 10. My AI challenge log

[MAX DECIDES: your AI challenge log: the case where you challenged or corrected the AI, in your own words]

## 11. Locked Changed-Input Record

| Field | Entry |
|---|---|
| Input changed | ACI market price, USD per share (`engine.py --aci-price`) |
| Old value (units) | $13.09 per share, 2026-10-16 close |
| New value (units) | [MAX DECIDES] |
| Why this input (not already visible in the stress table) | [MAX DECIDES] |
| My AI-off prediction: direction and size for value gap, alpha, ACI return, state, ACI weight, reserve mix | [MAX DECIDES] |
| Expected decision effect | [MAX DECIDES] |
| Prediction commit (committed alone, before the run) | [MAX DECIDES] |
| Command run | `.\.venv\Scripts\python engine.py --aci-price NEW_PRICE` (output: `output/locked_run.md`) |
| Run commit (output file only) | [MAX DECIDES] |
| Actual result | [MAX DECIDES] |
| Actual decision effect | [MAX DECIDES] |
| Reconciliation and diagnosis (from the preserved output) | [MAX DECIDES] |

## 12. AI-use register

| Tool (as exposed) | Date | Task | Material output | Disposition and reason | Independent check |
|---|---|---|---|---|---|
| Claude (Anthropic, Claude Opus 5.5) in Claude Code, VS Code | 2026-12-03 | Read brief and repos; plan, gap map | Branch plan, integration design | [MAX DECIDES] | Brief, checklist, syllabus (due date) |
| Claude (Anthropic, Claude Opus 5.5) | 2026-12-09 | Port P1/P2 engines; shared inputs; contract; engine; tests | `corporate.py`, `portfolio.py`, `market_inputs.py`, `interface.py`, `engine.py`, tests | [MAX DECIDES] | Known answers $17.89 and P2 35/5/0/60; interface checks |
| Claude (Anthropic, Claude Opus 5.5) | 2026-12-09 | AI component code and guard | `ai_monitor.py`, prompt, guard tests | [MAX DECIDES] | One negative test per guard check |
| Purdue GenAI Studio, `gpt-oss:120b` | 2026-12-09T18:39:45+00:00 | Extract trigger facts from the Q2 FY2026 release | Six values with quotes (section 8) | [MAX DECIDES] | Code guard; my check of net sales against the release (section 9) |
| Claude (Anthropic, Claude Opus 5.5) | 2026-12-10 | Narrow the guard sign rule (as I specified) | `ai_monitor.py` change and four tests | [MAX DECIDES] | Saved run1 replays and passes; other checks unchanged |
| Claude (Anthropic, Claude Opus 5.5) | 2026-12-10 | First drafts of the memo, this record, the launch post and the manifest | Drafts with [MAX DECIDES] placeholders | [MAX DECIDES] | Every number traced to the visible output |

Reused work from Project 1 and Project 2 is listed file by file in [reuse-ledger.md](reuse-ledger.md).

## 13. Cold run

[MAX DECIDES: date, machine, folder, elapsed time, first failure and fix, visible output reached; video link]

## 14. Limitations

- Stale market inputs (frozen as known on 2026-10-16).
- One release: P1's INITIATE rule needs two consecutive quarters and a quantified turnaround plan, so this source cannot reach INITIATE.
- ACI risk comes from a single-index model with an assumed 25% idiosyncratic volatility. ACI's worst 12-month loss counts only the beta x VT part.
- The 5-point grid makes ACI's effective maximum 5%, below the 8% issuer limit.
- The margin check tolerance is 0.05 pt, because the release rounds the margin to 0.1 pt.
