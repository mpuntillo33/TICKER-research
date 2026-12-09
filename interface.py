"""Interface contract: how the corporate component (ACI, P1) feeds the investment component (reserve, P2).

Education only, not investment advice.

| Field     | From                          | Contract                                                                  |
|-----------|-------------------------------|---------------------------------------------------------------------------|
| beta      | corporate.wacc_build(price)   | ACI levered beta (Damodaran grocery 0.85 relevered at ACI's market D/E)   |
| alpha     | corporate value V, price P    | (V / P) ** (1 / HORIZON_YEARS) - 1: the value gap closed evenly over the  |
|           |                               | mandate's 5-year horizon. V = P gives alpha 0, so ACI earns exactly its   |
|           |                               | cost of equity (DGS10 + beta x ERP), the same formula on both sides.      |
| idio_vol  | analyst assumption            | IDIO_VOL, annual; added to beta x VT risk (single-index model)            |
| cap       | corporate.trigger_state()     | ISSUER_CAP if state is INITIATE, else 0. Never above the 8% issuer limit. |

Units: decimals per year (0.05 = 5%); price and value in USD per diluted share; one as-of date
(market_inputs.AS_OF). portfolio.expected_returns() computes ACI = DGS10 + beta x ERP + alpha.
"""
from __future__ import annotations

HORIZON_YEARS = 5      # P2 mandate: rolling five-year periods
IDIO_VOL = 0.25        # analyst planning assumption (disclosed), not estimated from ACI's merger-distorted history
ISSUER_CAP = 0.08      # P2 mandate single-issuer limit


def aci_sleeve(value: float, price: float, beta: float, state: str) -> dict:
    """The only object that crosses from the corporate component to the investment component."""
    if not (value > 0 and price > 0):
        raise ValueError(f"Value ({value}) and price ({price}) must be positive USD per share.")
    if not 0 < beta < 5:
        raise ValueError(f"Beta {beta} is outside 0-5.")
    alpha = (value / price) ** (1 / HORIZON_YEARS) - 1
    return {"value": value, "price": price, "beta": beta, "alpha": alpha, "idio_vol": IDIO_VOL,
            "state": state, "cap": ISSUER_CAP if state == "INITIATE" else 0.0}
