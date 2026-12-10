# Decision Memo: Integrated ACI + Reserve Portfolio System

**AI use:** I used Claude (Anthropic, Claude Opus 5.5) to help write the code, tests and first drafts of this memo, and Purdue GenAI Studio (model `gpt-oss:120b`) inside the system to read ACI's Q2 FY2026 earnings release. The analysis and the decision are mine (Max Puntillo). The full record is in [validation-and-ai-use.md](validation-and-ai-use.md).
**Education only, not investment advice.**

To: Investment committee, $100 million reserve · From: Max Puntillo, lead analyst · Market inputs as known on **2026-10-16** (stale; see limitations) · Numbers frozen at tag `capstone-rc1`; every figure traces to [output/visible_output.md](../output/visible_output.md)

## Recommendation

**Part (a), the action:** [MAX DECIDES: ACI weight, reserve mix, and the conditions attached to them]

**Part (b), the system:** [MAX DECIDES: approve, revise, defer or reject the system for decision use, and why]

**Committee ask:** [MAX DECIDES]

### What the system's rules output (mechanical; the recommendation above is mine)

| Output | Value |
|---|---|
| Reserve portfolio decision rule | ALLOCATE (no stop condition fired) |
| Constrained lowest-risk mix | BIL 45% / IEF 5% / LQD 5% / VT 45% / ACI 0% |
| Mix return / volatility / worst 12 months | 6.52% / 7.44% / -10.7% |
| Allocation range across feasible stress cases | BIL 35-60%; IEF 0-5%; LQD 0-5%; VT 40-60%; ACI 0-0% |
| ACI corporate state (P1 trigger rule) | WATCH |
| ACI weight cap | 0% (8% issuer limit applies only if the state is INITIATE) |
| Mix without the corporate gate | BIL 55% / IEF 5% / LQD 5% / VT 30% / ACI 5% |

**Range rule:** each sleeve's range runs from its lowest to its highest weight across the stress cases that still pass the mandate.

## How the two components connect

The corporate component (my Project 1 DCF of ACI) sends three things to the investment component (my Project 2 reserve optimizer): ACI's value gap, its beta, and its trigger state.

- Value-gap alpha = ($17.89 / $13.09)^(1/5) - 1 = **6.45%** a year, the gap closed evenly over the mandate's five-year horizon.
- ACI expected return = DGS10 5.10% + 1.78 x ERP 4.14% + 6.45% = **18.91%**. ACI risk = beta x VT plus a 25% idiosyncratic volatility (my assumption) = 36.48%.
- ACI's cap is 0% unless P1's trigger rule says INITIATE.

**The contradiction the system catches:** on return alone the optimizer wants ACI at 5% (BIL 55% / IEF 5% / LQD 5% / VT 30% / ACI 5%). The corporate state is WATCH, so ACI is held at 0%. The corporate verdict binds the portfolio, not the other way round.

## Evidence and as-of dates

- **ACI value:** DCF base **$17.89** per share (low case $7.92, high case $24.74) against a price of **$13.09** (2026-10-16 close). Cost of equity 12.47%; WACC built at 7.67% and rounded to 7.7%, as in P1. All 12 P1 engine checks pass.
- **ACI operating facts** (Q2 FY2026 earnings release, 8-K of 2026-10-13, extracted by GenAI Studio and passed by the code guard): identical sales ex-fuel -0.8%; adjusted EBITDA $784.0m; margin 4.1% of net sales of $18,894.7m; net debt ratio 2.42; full-year outlook withdrawn. The turnaround plan does not yet quantify cost savings (my fact, not extracted).
- **Why WATCH:** no quarter shows identical sales >= 0% with margin >= 4.3%, and the turnaround plan does not quantify savings. No do-not-initiate trigger fires: identical sales are not below -1.0%, margin is not below 4.0%, and net debt is not above 2.75.
- **Market inputs**, one set for both components: DGS10 5.10% (observed 2026-10-15, known 2026-10-16); DGS3MO 4.28%; Baa 6.47% (September monthly); ERP 4.14% (Damodaran, over DGS10). Risk uses 59 monthly returns, 2021-10 to 2026-09.

## Material assumptions and sensitivities

| Stress (one input at a time) | Mix (BIL / IEF / LQD / VT / ACI) | Largest move |
|---|---|---:|
| Equity premium -1 pt / +1 pt | 40/0/0/60/0 · 60/0/0/40/0 | 15 / 15 pts |
| T-bill -50 bp / +50 bp | 45/0/5/50/0 · 55/0/5/40/0 | 5 / 10 pts |
| Risk window: last 36 months | 45/5/5/45/0 | 0 pts |
| Costs +25 bp / +50 bp | 40/5/5/50/0 · 35/5/5/55/0 | 5 / 10 pts |
| Reserve minimum 10% | 45/5/5/45/0 | 0 pts |
| Historical average returns | 60/0/0/40/0 | 15 pts |

Every stress case stays feasible and none moves a weight 25 points or more, so the rule output is ALLOCATE. My assumptions: the 25% idiosyncratic volatility and the five-year gap-closing horizon. Neither moves today's mix, because ACI's cap is 0%.

**Re-baselined from Project 2.** P2 (as known 2026-10-05; equity = T-bill + 4.00% ERP) gave BIL 35% / IEF 5% / LQD 0% / VT 60% and rule output PILOT. With one risk-free rate, ERP and as-of date for both components, the mix is BIL 45% / IEF 5% / LQD 5% / VT 45% / ACI 0% and the rule output is ALLOCATE. VT now rides on DGS10, not the T-bill, so the T-bill stress no longer moves equity. [MAX DECIDES: how much weight the change from PILOT to ALLOCATE carries in part (a)]

## Risks, limits and triggers

**What the system cannot establish:** [MAX DECIDES]

**Reversal triggers:** [MAX DECIDES]

**Limitations recorded in the output:** market inputs are frozen as known on 2026-10-16 and were not refreshed for the submission date (2026-12-10); the AI component reads one release, while P1's INITIATE rule needs two consecutive quarters; ACI's risk comes from a single-index model, not its own price history.

## AI use and checks

The in-system AI call and its guard, the guard repair (the first live response was rejected by an over-broad sign rule, the rule was narrowed, and the same response then passed), my Locked Changed-Input Record and my AI challenge log are in [validation-and-ai-use.md](validation-and-ai-use.md).
