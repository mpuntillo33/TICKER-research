# Locked Changed-Input Record

## Prediction (written before the run, AI-off)

Written by Max Puntillo on 2026-12-10 at 11:14 ET, without AI help, against the frozen baseline (tag capstone-rc1).

**Baseline (from output/visible_output.md):** ACI price $13.09; P1 value $17.89; state WATCH; ACI weight 0%; mix BIL 45% / IEF 5% / LQD 5% / VT 45%; rule output ALLOCATE.

**Input I am changing:** ACI price, from $13.09 to $14.09 per share (up $1.00, about 7.6%).

**Expected direction, with a reason for each call:**
- ACI value:The value goes up because the P1 intrinsic value per share has risen, which reflects the intrinsic value rising.
- State: INITIATE because the intrinsic value has gone up enough to justify the allocation of more investment into ACI stock.
- ACI weight (baseline 0%): 5% because the intrinsic value has risen enough to justify some allocation of capital
- Reserve mix (baseline 45/5/5/45): BIL 45% / IEF 0% / LQD 5% / VT 45% / ACI 5% because there is enough of an intrinsic value increase in the P1 price of ACI to justify a whole 5% allocation, because the system moves weights in 5 point steps.

**Action named (decision line, with ACI weight):** ALLOCATE with ACI at 5% 

**Command I will run:** `.\.venv\Scripts\python engine.py --aci-price 14.09`

**Output file:** output/locked_run.md

## Result 

Run on 2026-12-10 at 11:16 ET. Command: `.\.venv\Scripts\python engine.py --aci-price 14.09`. Output: output/locked_run.md (commit 831bd4a). Baseline: output/visible_output.md (tag capstone-rc1). As-of state: market inputs frozen as known 2026-10-16.

| Call | Predicted | Observed | Match? |
|---|---|---|---|
|ACI value (P1 intrinsic value per share)| Up |$17.89, unchanged| no |
| State | INITIATE | WATCH | no |
| ACI weight | 5% | 0% | no |
| Reserve mix | BIL 45 / IEF 0 / LQD 5 / VT 45 / ACI 5 | BIL 45 / IEF 5 / LQD 5 / VT 45 / ACI 0 (same as baseline) | no |
| Action named | ALLOCATE with ACI at 5% | ALLOCATE with ACI at 0% | Partly: ALLOCATE matched, ACI weight did not. |

**Decision effect:** ACTION HOLDS 
**One number that supports it:** Intrinsic value of $17.89 remained unchanged.
**One reversal condition:** If there are 2 consecutive quarters with identical sales ≥ 0% and margin ≥ 4.3%, the state changes from WATCH to INITIATE, the ACI weight goes from 0% to 5%, and the action changes to ALLOCATE with ACI at 5%.

## Diagnosis (only if my prediction missed)

**Calls that missed:** ACI value, state, ACI weight, reserve mix, and the ACI-weight part of the action (ALLOCATE itself matched).

**Rows of the output that moved:** levered beta, cost of equity, WACC (built), value-gap alpha, ACI expected return, ACI volatility, and the unconstrained optimizer mix (output/locked_run.md vs output/visible_output.md).

**Rows of the output that did not move:** DCF value per share ($17.89), ACI corporate state (WATCH), ACI weight cap and weight (0%), reserve mix (45/5/5/45/0), rule output (ALLOCATE).

**First broken assumption:** I assumed intrinsic value would increase as the stock price increased, but the output shows that it remained unchanged .

**What I believed that turned out wrong:** I believed intrinsic value would increase but it remained unchanged.

**What I would check or change as a result:** I would assume the intrinsic value would not change based on stock price and would instead expect the implied return to change.

I did not change the prediction above.