# Validation and AI-Use Record: Integrated ACI + Reserve Portfolio System

**AI use:** I used Claude (Anthropic, Claude Opus 5.5) to help write the code, tests and first drafts of this record, and Purdue GenAI Studio (model `gpt-oss:120b`) inside the system to read ACI's Q2 FY2026 earnings release. I also used a Claude chat (Claude Sonnet 5.5 and Claude Opus 5.5) to review the plan, check the form of my Locked record and drafts, and help with commands. The analysis and the decision are mine (Max Puntillo).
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

**Revisions.** Every market value is stored with its observation date and the date it was known (`data/market_as_known.csv`). `market_inputs.py` refuses any value not yet observed and known by the as-of date. Baa is the ALFRED vintage known on 2026-10-05. Later revisions to any series are not applied; that is part of the stale-inputs limitation.

**Licensing.** SEC EDGAR filings (the 10-K, 10-Q and the Q2 FY2026 release, 8-K Ex. 99.1) are public filings. FRED/ALFRED series are cited by series ID and used under FRED's terms. The Damodaran ERP comes from his public data page and is cited. Yahoo Finance prices are used for coursework only. The release text sent to Purdue GenAI Studio is a public SEC filing. I did not review GenAI Studio's terms in full; the text sent is a public SEC filing and no personal data was sent.

**Privacy.** The live call sends only the model name, temperature 0 and the prompt with the public release text (`ai_monitor.py`, `extract_triggers()`); the only headers are the authorization key and the content type. No personal data is sent to the model. The key is read from the gitignored `.env` and is never printed, logged or committed.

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

`pytest -q`: **85 passed** (run on 2026-12-10 against the code at `capstone-rc1`; the cold-run log is in section 13).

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

**Interface checks as run** (one row per PASS line in [output/visible_output.md](../output/visible_output.md), "Interface checks"; the same 11 lines appear in [output/locked_run.md](../output/locked_run.md)):

| # | Check (`engine.check_interfaces()`) | Result |
|---:|---|---|
| 1 | Same risk-free rate on both sides (DGS10) | PASS |
| 2 | Same ERP on both sides | PASS |
| 3 | Same as-of date on both sides | PASS |
| 4 | Same equity convention (DGS10 + beta x ERP) | PASS |
| 5 | ACI return in decimals per year, within -50%..+100% | PASS |
| 6 | ACI return = risk-free + beta x ERP + alpha (contract) | PASS |
| 7 | ACI cost of equity matches corporate.py | PASS |
| 8 | ACI cap is 0 unless state is INITIATE, never above 8% | PASS |
| 9 | Every mix holds ACI at or below its cap and sums to 100% | PASS |
| 10 | Corporate checks all pass (P1 engine) | PASS |
| 11 | Trigger facts reached the corporate rule only through the AI guard | PASS |

## 6. Stress and sensitivity

The stress table, the allocation range (BIL 35-60%; IEF 0-5%; LQD 0-5%; VT 40-60%; ACI 0-0%) and the decision rule are in the visible output. The largest single-input move is 15 points (equity premium -1 pt, equity premium +1 pt, and historical average returns), below the 25-point stop condition.

## 7. Failure budget (exactly three slots)

| Priority | Failure mode | Evidence / uncertainty | Decision impact | Decisive test | Response / owner |
|---:|---|---|---|---|---|
| 1 | Market inputs are stale | Frozen as known on 2026-10-16 (`data/market_as_known.csv`); the output's named limitation says so | Alpha, ACI's and VT's expected returns, and the mix could move; ACI stays 0% unless the state changes | Re-run with values known on the decision date and compare with the output; a state change or a move of 5 points or more in the mix would show it | The system names the limitation but does not refresh; approval takes effect only after a refresh; owner: me |
| 2 | The AI reads one release, so INITIATE cannot be reached | Only `data/aci_q2fy2026_release.txt`; the rule needs 2 consecutive quarters (`corporate.py`, init_quarters 2) | ACI's 0% is by construction, not evidence that two quarters failed | Feed a second guard-verified release (Q3 FY2026) through the system; does the state change and does the guard pass a differently worded release | System holds WATCH and ACI 0%; I re-run each quarter and check the guard on the new release; owner: me |
| 3 | The guard fails closed and may refuse a correct extraction | Run 1 was rejected on a correct value (`data/ai_response_aci_q2fy2026_run1_rejected.json`); margin tolerance 0.05 pt and run 1 sat at 0.049 | A refused extraction gives UNVERIFIED and ACI 0%; the committee loses the trigger evidence, not money | A new release where the guard rejects values I can confirm by hand, or a margin gap above 0.05 pt | Fails closed and prints the reasons; I check any refusal against the release before changing a rule; owner: me |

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

The first live GenAI Studio response (gpt-oss:120b, temperature 0, 2026-12-09) returned net sales of $18,894.7 million with the quote "Net sales and other revenue decreased 0.1% to $18,894.7 million", and my code guard rejected it because the value was positive but its quote said "decrease". The status went to UNVERIFIED and ACI was held at 0%. Before changing anything, I checked line 22 of the release: "decreased" describes the 0.1% change, and $18,894.7 million is a positive dollar level, so the AI was right and the guard was wrong. The rule was too crude: it failed any positive value whose quote contained "decrease" or "decline", whatever number the word referred to. I kept the rejected response unedited (commit 1273b6e) and specified a narrower rule: the sign check applies only to change fields like identical sales, not to levels like net sales, EBITDA, margin or the net debt ratio. Claude Code made that change and added four tests (commit 13b018c). I then replayed the same saved response, with no new live call, and it passed: REPLAY, state WATCH, ACI 0% (commit 825fed9). The lesson I took is that validating AI output also means validating the guard, because a guard that fails closed for the wrong reason teaches you to ignore its failures.

## 11. Locked Changed-Input Record

My record, written and committed by me: [locked-changed-input-record.md](locked-changed-input-record.md). Commits: prediction `26979b2` (committed alone, before the run); run `831bd4a` (output file only, [output/locked_run.md](../output/locked_run.md)); result and diagnosis `105c9ea`. The entries below are copied verbatim from that file.

| Field | Entry (verbatim from my record) |
|---|---|
| Input changed | ACI price, from $13.09 to $14.09 per share (up $1.00, about 7.6%). |
| Old value (units) | $13.09 |
| New value (units) | $14.09 per share |
| Why this input (not already visible in the stress table) | I chose ACI's price because the stress table does not move it. Price sets the value gap, which sets alpha, then ACI's expected return, then what the optimizer asks for in ACI. If the gate or the interface were wrong, this is where it would show. I expected the higher price to raise value and push the state to INITIATE, and the run shows whether the Project 1 trigger gate holds when the optimizer wants ACI. |
| My AI-off prediction | - ACI value:The value goes up because the P1 intrinsic value per share has risen, which reflects the intrinsic value rising.<br>- State: INITIATE because the intrinsic value has gone up enough to justify the allocation of more investment into ACI stock.<br>- ACI weight (baseline 0%): 5% because the intrinsic value has risen enough to justify some allocation of capital<br>- Reserve mix (baseline 45/5/5/45): BIL 45% / IEF 0% / LQD 5% / VT 45% / ACI 5% because there is enough of an intrinsic value increase in the P1 price of ACI to justify a whole 5% allocation, because the system moves weights in 5 point steps. |
| Expected decision effect | ALLOCATE with ACI at 5% |
| Command run | `.\.venv\Scripts\python engine.py --aci-price 14.09` |
| Actual result | See the result table below |
| Actual decision effect | See the decision effect below |
| Reconciliation and diagnosis | See the diagnosis below |

**Actual result** (verbatim):

| Call | Predicted | Observed | Match? |
|---|---|---|---|
|ACI value (P1 intrinsic value per share)| Up |$17.89, unchanged| no |
| State | INITIATE | WATCH | no |
| ACI weight | 5% | 0% | no |
| Reserve mix | BIL 45 / IEF 0 / LQD 5 / VT 45 / ACI 5 | BIL 45 / IEF 5 / LQD 5 / VT 45 / ACI 0 (same as baseline) | no |
| Action named | ALLOCATE with ACI at 5% | ALLOCATE with ACI at 0% | Partly: ALLOCATE matched, ACI weight did not. |

**Actual decision effect** (verbatim):

**Decision effect:** ACTION HOLDS 
**One number that supports it:** Intrinsic value of $17.89 remained unchanged.
**One reversal condition:** If there are 2 consecutive quarters with identical sales ≥ 0% and margin ≥ 4.3%, the state changes from WATCH to INITIATE, the ACI weight goes from 0% to 5%, and the action changes to ALLOCATE with ACI at 5%.

**Diagnosis** (verbatim):

**Calls that missed:** ACI value, state, ACI weight, reserve mix, and the ACI-weight part of the action (ALLOCATE itself matched).

**Rows of the output that moved:** levered beta, cost of equity, WACC (built), value-gap alpha, ACI expected return, ACI volatility, and the unconstrained optimizer mix (output/locked_run.md vs output/visible_output.md).

**Rows of the output that did not move:** DCF value per share ($17.89), ACI corporate state (WATCH), ACI weight cap and weight (0%), reserve mix (45/5/5/45/0), rule output (ALLOCATE).

**First broken assumption:** I assumed intrinsic value would increase as the stock price increased, but the output shows that it remained unchanged .

**What I believed that turned out wrong:** I believed intrinsic value would increase but it remained unchanged.

**What I would check or change as a result:** I would assume the intrinsic value would not change based on stock price and would instead expect the implied return to change.

I did not change the prediction above.

The only change to the Prediction section after commit 26979b2 was deleting the template instruction text from the ACI value label; the prediction wording is unchanged (`git diff 26979b2 105c9ea`).

## 12. AI-use register

| Tool (as exposed) | Date | Task | Material output | Disposition and reason | Independent check |
|---|---|---|---|---|---|
| Claude (Anthropic, Claude Opus 5.5) in Claude Code, VS Code | 2026-12-03 | Read brief and repos; plan, gap map | Branch plan, integration design | Modified. I checked the plan against the brief and checklist and sent the gaps back before the build. | Brief, checklist, syllabus (due date) |
| Claude (Anthropic, Claude Opus 5.5) | 2026-12-09 | Port P1/P2 engines; shared inputs; contract; engine; tests | `corporate.py`, `portfolio.py`, `market_inputs.py`, `interface.py`, `engine.py`, tests | Accepted after checks. The outputs match the known answers ($17.89 and P2's 35/5/0/60) and all 11 interface checks pass. | Known answers $17.89 and P2 35/5/0/60; interface checks |
| Claude (Anthropic, Claude Opus 5.5) | 2026-12-09 | AI component code and guard | `ai_monitor.py`, prompt, guard tests | Modified. I accepted the code, then changed the sign rule after the guard rejected a correct value (row 5). | One negative test per guard check |
| Purdue GenAI Studio, `gpt-oss:120b` | 2026-12-09T18:39:45+00:00 | Extract trigger facts from the Q2 FY2026 release | Six values with quotes (section 8) | Accepted after the guard and my own check. The first response was rejected by the guard; I checked net sales against line 22 of the release, judged the value correct, and the same response then passed. | Code guard; my check of net sales against the release (section 9) |
| Claude (Anthropic, Claude Opus 5.5) | 2026-12-10 | Narrow the guard sign rule (as I specified) | `ai_monitor.py` change and four tests | Accepted. I specified the narrower rule, Claude Code made the change and added tests, and the saved response replays and passes. | Saved run1 replays and passes; other checks unchanged |
| Claude (Anthropic, Claude Opus 5.5) | 2026-12-10 | First drafts of the memo, this record, the launch post and the manifest | Drafts with placeholders for my sections | Modified. I rewrote the recommendation, reversal conditions and my own sections and checked every number against the visible output. | Every number traced to the visible output |
| Claude chat (Claude Sonnet 5.5 and Claude Opus 5.5) | 2026-12-03 to 2026-12-10 | Plan review, checklist, form-only checks of my Locked record, commands and draft review, video scripts and caption correction | Review comments and commands | Modified. I used it for plan review, form checks and commands, and it drafted the failure budget, these dispositions, the integrity reason, the PILOT-to-ALLOCATE note, "why this input" and the challenge log from the repo facts; I reviewed them against the output and kept them where they were true. | Every number in those drafts traces to output/visible_output.md, output/locked_run.md or the commits named; my Locked prediction and diagnosis were written without AI, and the chat only checked their form. |

Reused work from Project 1 and Project 2 is listed file by file in [reuse-ledger.md](reuse-ledger.md).

## 13. Cold run

Highest-risk claim this cold run targets: A clean clone reproduces ALLOCATE, WATCH and ACI 0% (mix 45/5/5/45/0) from the README commands alone.

- Date and machine: 2026-12-10, my Windows laptop
- Folder and clone name: C:\Users\maxpu\capstone-app (fresh clone of CAPSTONE at 2677d61, fresh .venv)
- Elapsed time: about 1 min, from file timestamps (folder created 10:08:44 PM, visible output written 10:09:21 PM)
- First failure and fix: none
- Visible output reached: ALLOCATE, WATCH, ACI 0%, mix BIL 45 / IEF 5 / LQD 5 / VT 45, AI status REPLAY (guard passed)
- pytest count: 85 passed
- Video link: not separately recorded; the live run is shown in Video 3

## 14. Limitations

Each limitation points to the memo condition or reversal trigger it drives.

| Limitation | Drives (decision memo) |
|---|---|
| Stale market inputs (frozen as known on 2026-10-16). | Part (b) condition: approval takes effect only once the market inputs are refreshed to the decision date. |
| One release: P1's INITIATE rule needs two consecutive quarters and a quantified turnaround plan, so this source cannot reach INITIATE. | INITIATE reversal trigger (two consecutive quarters, quantified savings); part (b) condition: trigger facts from a guard-verified release. |
| The turnaround-plan flag is an analyst fact (`turnaround_plan_quantified=False`), not extracted. | INITIATE reversal trigger: the turnaround plan quantifies its cost savings. |
| ACI risk comes from a single-index model with an assumed 25% idiosyncratic volatility. ACI's worst 12-month loss counts only the beta x VT part. | Binds only once the INITIATE trigger opens ACI's cap; listed under "What the system cannot establish". |
| The 5-point grid makes ACI's effective maximum 5%, below the 8% issuer limit. | INITIATE reversal trigger: "up to the 5% grid maximum". |
| The margin check tolerance is 0.05 pt, because the release rounds the margin to 0.1 pt. | Part (b) condition: if the guard fails, the system returns UNVERIFIED and holds ACI at 0%. |

## 15. Evidence graph: memo claims to output and checks

| Memo claim | Supporting output line or file | Check that confirmed it |
|---|---|---|
| Reserve rule output is ALLOCATE; no stop condition fired | VO "Rule outputs": "Reserve portfolio decision rule: **ALLOCATE**", "No stop condition fired." | `tests/test_integration.py::test_end_to_end_capstone_baseline` |
| Mix BIL 45 / IEF 5 / LQD 5 / VT 45 / ACI 0; 6.52% return, 7.44% volatility, -10.7% worst 12 months | VO portfolio table, "Constrained lowest-risk mix" row | `test_end_to_end_capstone_baseline` pins the weights; interface check 9. The return, volatility and worst-12-month figures are output only (no separate test) |
| Range BIL 35-60%; IEF 0-5%; LQD 0-5%; VT 40-60%; ACI 0-0% | VO "Allocation range" line and stress table | Interface check 9 (every stress mix holds ACI at or below its cap and sums to 100%) |
| ACI corporate state is WATCH | VO "Corporate state (P1 trigger rule): **WATCH**" and its two reasons | `tests/test_interface.py::test_trigger_known_answer_p1_q2_facts_is_watch` |
| Trigger facts: identical sales -0.8%, margin 4.1%, net debt ratio 2.42, guidance withdrawn | VO "Verified facts" table with quotes | AI guard (`validate_extraction()`), interface check 11; my check of net sales against the release (section 9) |
| DCF value $17.89 (low $7.92, high $24.74) against $13.09 | VO corporate table | `tests/test_corporate.py::test_known_answer_p1_base_value_17_89`; 12 of 12 P1 engine checks |
| Alpha 6.45%; ACI expected return 18.91%; volatility 36.48% | VO "Interface" section | Interface checks 5-7; `tests/test_interface.py::test_aci_risk_single_index_model` |
| Without the gate the optimizer holds ACI at 5% (55/5/5/30/5); with WATCH it is 0% | VO "Contradiction caught" line | `tests/test_integration.py::test_contradiction_corporate_verdict_binds_the_optimizer`; interface check 8 |
| Re-baselined from P2: 35/5/0/60 PILOT became 45/5/5/45/0 ALLOCATE | VO "Re-baselined from Project 2" note | `tests/test_portfolio.py::test_known_answer_p2_base_mix_35_5_0_60` (pinned old result) |
| One risk-free rate, ERP and as-of date for both components | VO "As-of dates"; interface checks 1-4 | `tests/test_market_inputs.py`; `tests/test_integration.py::test_shared_input_failure_one_side_drifts` |
| A +$1.00 price change moved alpha from 6.45% to 4.89% but did not change the state or the mix | [output/locked_run.md](../output/locked_run.md) "Interface" and "Rule outputs" | Locked record (section 11); `tests/test_integration.py::test_aci_price_flag_writes_locked_file_only` |
| The guard rejected a correct extraction; the rule was narrowed; the saved response then passed unedited | `data/ai_response_aci_q2fy2026_run1_rejected.json`; VO "AI status: REPLAY ... guard passed" | `tests/test_ai_monitor.py::test_saved_run1_response_now_validates`; commits `1273b6e`, `13b018c`, `825fed9` (section 9) |

VO = [output/visible_output.md](../output/visible_output.md).

## 16. Recommendations, conditions, reversal triggers and committee ask

Copied from [decision-memo.md](decision-memo.md).

| Recommendation | Condition | Reversal trigger | Committee ask |
|---|---|---|---|
| Part (a): Keep ACI on WATCH and hold it at 0% of the reserve. Allocate the rest as the rule outputs: BIL 45 / IEF 5 / LQD 5 / VT 45. The valuation gap ($17.89 vs $13.09) and the optimizer both favor ACI, but the Project 1 trigger rules say not yet, and the integration lets that verdict win. | Do not approve any ACI weight until the INITIATE conditions above are met (memo, committee ask) | Move to INITIATE (ACI weight can rise above 0%, up to the 5% grid maximum): if there are 2 consecutive quarters with identical sales ex-fuel >= 0% and adjusted EBITDA margin >= 4.3%, and the turnaround plan quantifies its cost savings, and the price is at or below $15.<br><br>Move to DO NOT INITIATE: if a quarter breaches the do-not-initiate thresholds: identical sales ex-fuel below -1.0%, adjusted EBITDA margin below 4.0%, or net debt ratio above 2.75. Today's values are -0.8% identical sales, 4.1% margin and a 2.42 net debt ratio. | Approve the 45/5/5/45/0 mix with ACI at 0%, and approve the system for quarterly re-runs. Do not approve any ACI weight until the INITIATE conditions above are met. |
| Part (b): I approve the system for use on this reserve, with conditions. Two things in the evidence support that. First, the integration caught a contradiction I would have missed: the optimizer wanted 5% in ACI, and the Project 1 trigger state (WATCH) correctly held it at 0%. My own AI-off prediction in the Locked record expected INITIATE and a 5% weight, and the system showed that was wrong. A +$1.00 price change moved alpha from 6.45% to 4.89% but did not change the state or the mix. Second, the guard rejected a correct AI extraction for the wrong reason, I found and fixed the rule, and the saved response then passed unedited. | Approval takes effect only once the market inputs are refreshed to the decision date (they are frozen as of 2026-10-16) and holds only while the trigger facts come from a guard-verified release. If either lapses, the system must return UNVERIFIED and hold ACI at 0%. | If either lapses, the system must return UNVERIFIED and hold ACI at 0% (memo, part (b) conditions) | Approve the 45/5/5/45/0 mix with ACI at 0%, and approve the system for quarterly re-runs. Do not approve any ACI weight until the INITIATE conditions above are met. |

## 17. Integrity checkpoint disposition

Options: **GO** / **GO WITH NAMED LIMITATION** / **NO-GO**

Disposition: GO WITH NAMED LIMITATION

Reason: The decision stands because ACI is held at 0% and every trigger fact passed the code guard. The named limitation is stale market inputs (frozen as known on 2026-10-16). It matters because alpha, ACI's expected return and VT's expected return all depend on them, so my approval takes effect only once the inputs are refreshed to the decision date.
