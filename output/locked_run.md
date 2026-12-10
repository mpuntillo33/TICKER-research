# Locked changed-input run: integrated ACI + reserve system

**AI use:** Built with Claude (Anthropic, Claude Opus 5.5), which helped write the code and drafts. The in-system AI call (trigger extraction) uses Purdue GenAI Studio; its status is below. The analysis and the decision are Max Puntillo's. **Education only, not investment advice.**

**Changed input:** ACI price $13.09 (2026-10-16 close) -> **$14.09** for this run only. Baseline: `output/visible_output.md`.

## As-of dates

- Market inputs frozen as known on **2026-10-16**.
- Risk-free rate (DGS10) 5.10%: observation 2026-10-15, known 2026-10-16.
- ACI price $13.09: 2026-10-16 close (this run uses $14.09).
- T-bill (DGS3MO) 4.28%: observation 2026-10-15, known 2026-10-16. Baa 6.47%: 2026-09 monthly. ERP 4.14%: Damodaran implied, over DGS10, 2026-09.
- ACI fundamentals: FY2025 10-K, Q1 FY2026 10-Q, Q2 FY2026 earnings release (8-K, 2026-10-13); bridge balance sheet 2026-09-12.
- Price history for risk: monthly adjusted closes 2021-10-01 to 2026-09-01, 59 months.

**Named limitation: stale inputs.** Market inputs are frozen at 2026-10-16 and were not refreshed for the submission date (2026-12-10). Rates, ACI's price and ACI's filings may have moved since. Re-run on current values before any money moves.

## Corporate component: ACI (Project 1 engine)

| Item | Value |
|---|---:|
| Levered beta (0.85 unlevered, relevered at market D/E) | 1.71 |
| Cost of equity = DGS10 + beta x ERP | 12.20% |
| WACC (built 7.69%, rounded to 0.1 pt as in P1) | 7.7% |
| DCF value per share, base | $17.89 |
| Case: Low: comps stay negative, margin slips | $7.92 |
| Case: Base | $17.89 |
| Case: High: turnaround works by FY2028 | $24.74 |
| ACI price used | $14.09 |
| P1 engine checks | 12 of 12 pass |

## AI component and corporate state

- AI status: REPLAY: replay of the saved live response, Purdue GenAI Studio model `gpt-oss:120b`, called 2026-12-09T18:39:45+00:00; guard passed.
- Source: `data/aci_q2fy2026_release.txt` (ACI Q2 FY2026 earnings release, 8-K, 2026-10-13); prompt: `prompts/aci_trigger_extraction.md`; saved response: `data/ai_response_aci_q2fy2026.json`.

Verified facts (second quarter of fiscal 2026), each with its verbatim quote from the release:

| Field | Value | Quote |
|---|---:|---|
| Net sales and other revenue ($m) | 18,894.7 | "Net sales and other revenue decreased 0.1% to $18,894.7 million for the 12 weeks ended September 12, 2026" |
| Identical sales ex-fuel | -0.8% | "Identical sales decreased 0.8%" |
| Adjusted EBITDA ($m) | 784.0 | "Adjusted EBITDA of $784 million" |
| Adjusted EBITDA margin | 4.1% | "Adjusted EBITDA was $784.0 million, or 4.1% of Net sales and other revenue" |
| Net debt ratio | 2.42 | "Total Net debt ratio 2.42" |
| Guidance status | withdrawn | "the Company is no longer providing a fiscal 2026 outlook" |

- Turnaround plan quantifies cost savings: no (analyst fact, not extracted: the plan is due by the Q4 FY2026 call).
- Corporate state (P1 trigger rule): **WATCH**
  - Not 2 consecutive quarters with identical sales >= 0% and margin >= 4.3%
  - Turnaround plan does not quantify cost savings

## Interface: what crosses from ACI to the reserve portfolio

- Value-gap alpha = (value / price)^(1/5) - 1 = ($17.89 / $14.09)^(1/5) - 1 = **4.89%** a year.
- ACI expected return = DGS10 5.10% + 1.71 x ERP 4.14% + alpha 4.89% = **17.08%**.
- ACI risk = beta x VT + idiosyncratic 25% (analyst assumption) = volatility 35.77%.
- ACI weight cap: **0%** (8% issuer limit only if state is INITIATE; the 5-point grid makes the effective maximum 5%).
- **Contradiction caught:** without the corporate gate the optimizer would hold ACI at 5% (BIL 60% / IEF 0% / LQD 0% / VT 35% / ACI 5%); the corporate state is WATCH, so ACI is held at 0%.

## Investment component: reserve portfolio (Project 2 engine)

| Sleeve | Expected return | Volatility |
|---|---:|---:|
| BIL | 4.14% | 0.49% |
| IEF | 4.95% | 7.72% |
| LQD | 5.58% | 9.87% |
| VT | 9.18% | 14.92% |
| ACI | 17.08% | 35.77% |

| Portfolio | Weights | Return | Volatility | Worst 12 mo | Verdict |
|---|---|---:|---:|---:|---|
| Equal weight (baseline 1) | BIL 25% / IEF 25% / LQD 25% / VT 25% | 5.96% | 7.55% | -14.5% | FAIL: Return objective |
| 40/60 LQD/VT benchmark (baseline 2) | BIL 0% / IEF 0% / LQD 40% / VT 60% | 7.74% | 12.33% | -20.6% | FAIL: Reserve-eligible weight |
| Constrained lowest-risk mix | BIL 45% / IEF 5% / LQD 5% / VT 45% / ACI 0% | 6.52% | 7.44% | -10.7% | PASS |

Stress run (each case changes one input):

| Case | Constrained mix | Return | Volatility | Largest weight move |
|---|---|---:|---:|---:|
| Base case | BIL 45% / IEF 5% / LQD 5% / VT 45% / ACI 0% | 6.52% | 7.44% | 0 pts |
| Equity premium -1 pt | BIL 40% / IEF 0% / LQD 0% / VT 60% / ACI 0% | 6.57% | 9.01% | 15 pts |
| Equity premium +1 pt | BIL 60% / IEF 0% / LQD 0% / VT 40% / ACI 0% | 6.56% | 6.05% | 15 pts |
| T-bill signal -50 bp | BIL 45% / IEF 0% / LQD 5% / VT 50% / ACI 0% | 6.51% | 7.92% | 5 pts |
| T-bill signal +50 bp | BIL 55% / IEF 0% / LQD 5% / VT 40% / ACI 0% | 6.51% | 6.45% | 10 pts |
| Risk window: last 36 months | BIL 45% / IEF 5% / LQD 5% / VT 45% / ACI 0% | 6.52% | 5.76% | 0 pts |
| Costs +25 bp per year | BIL 40% / IEF 5% / LQD 5% / VT 50% / ACI 0% | 6.52% | 8.18% | 5 pts |
| Costs +50 bp per year | BIL 35% / IEF 5% / LQD 5% / VT 55% / ACI 0% | 6.53% | 8.91% | 10 pts |
| Reserve minimum 10% | BIL 45% / IEF 5% / LQD 5% / VT 45% / ACI 0% | 6.52% | 7.44% | 0 pts |
| Historical returns, full 59 months | BIL 60% / IEF 0% / LQD 0% / VT 40% / ACI 0% | 6.61% | 6.05% | 15 pts |

Allocation range (min to max across feasible stress cases): BIL 35-60%; IEF 0-5%; LQD 0-5%; VT 40-60%; ACI 0-0%

**Re-baselined from Project 2.** P2 (as known 2026-10-05; equity = T-bill + 4.00% ERP) gave BIL 35% / IEF 5% / LQD 0% / VT 60%, rule output PILOT. The capstone uses one risk-free rate, ERP and as-of date for both components (equity = DGS10 + ERP, as known 2026-10-16), which gives BIL 45% / IEF 5% / LQD 5% / VT 45% / ACI 0%, rule output ALLOCATE. Why: VT now rides on DGS10, not the T-bill, so the T-bill stress no longer moves equity. The old inputs and result are kept as a pinned test.

## Interface checks

- PASS Same risk-free rate on both sides (DGS10)
- PASS Same ERP on both sides
- PASS Same as-of date on both sides
- PASS Same equity convention (DGS10 + beta x ERP)
- PASS ACI return in decimals per year, within -50%..+100%
- PASS ACI return = risk-free + beta x ERP + alpha (contract)
- PASS ACI cost of equity matches corporate.py
- PASS ACI cap is 0 unless state is INITIATE, never above 8%
- PASS Every mix holds ACI at or below its cap and sums to 100%
- PASS Corporate checks all pass (P1 engine)
- PASS Trigger facts reached the corporate rule only through the AI guard

## Rule outputs (mechanical; the two-part recommendation is the analyst's, in docs/decision-memo.md)

- Reserve portfolio decision rule: **ALLOCATE**
  - No stop condition fired.
- ACI corporate state: **WATCH**; ACI weight 0%.
