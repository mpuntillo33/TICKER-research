# Locked Changed-Input Record

## Prediction (written before the run, AI-off)

Written by Max Puntillo on 2026-12-10 at 11:14 ET, without AI help, against the frozen baseline (tag capstone-rc1).

**Baseline (from output/visible_output.md):** ACI price $13.09; P1 value $17.89; state WATCH; ACI weight 0%; mix BIL 45% / IEF 5% / LQD 5% / VT 45%; rule output ALLOCATE.

**Input I am changing:** ACI price, from $13.09 to $14.09 per share (up $1.00, about 7.6%).

**Expected direction, with a reason for each call:**
- ACI value (say which: P1 intrinsic value per share, the value gap, or the implied return):The value goes up because the P1 intrinsic value per share has risen, which reflects the intrinsic value rising.
- State: INITIATE because the intrinsic value has gone up enough to justify the allocation of more investment into ACI stock.
- ACI weight (baseline 0%): 5% because the intrinsic value has risen enough to justify some allocation of capital
- Reserve mix (baseline 45/5/5/45): BIL 45% / IEF 0% / LQD 5% / VT 45% / ACI 5% because there is enough of an intrinsic value increase in the P1 price of ACI to justify a whole 5% allocation, because the system moves weights in 5 point steps.

**Action named (decision line, with ACI weight):** ALLOCATE with ACI at 5% 

**Command I will run:** `.\.venv\Scripts\python engine.py --aci-price 14.09`

**Output file:** output/locked_run.md

## Result (filled in after the run)

(leave empty until after the run)

## Diagnosis (only if my prediction missed)

(leave empty until after the run)