# Reuse ledger

What the capstone reuses from Project 1 (tag `p1-final`, branch PROJECT-1) and Project 2 (tag `p2-final`, branch PROJECT-2), what changed, and why. The CAPSTONE branch starts at `p2-final`. Earlier artifacts are preserved unchanged at their tags.

| Capstone file | Source (tag:path) | Change for the capstone | Retest |
|---|---|---|---|
| `corporate.py` | `p1-final:analysis.py` | Renamed. Docstring header added. No logic change. | `tests/test_corporate.py`: $17.89 known answer; full match to P1's committed output |
| `portfolio.py` | `p2-final:engine.py` | Renamed. Docstring header added. No logic change. | `tests/test_portfolio.py`: 35/5/0/60 known answer |
| `tests/test_corporate.py` | `p1-final:tests/test_engine.py` | Imports `corporate`. Lab 09 path moved to `labs/Lab 09`. Comps test dropped (comps.py is not used by the capstone). Two tests added. | runs in pytest |
| `tests/test_portfolio.py` | `p2-final:tests/test_engine.py` | Imports `portfolio`. One test added (P2 base mix). | runs in pytest |
| `tests/fixtures/p1_visible_output.json` | `p1-final:outputs/visible_output.json` | Unchanged copy, used as a regression fixture. | n/a |
| `labs/Lab 09/proforma.py` | `p1-final:Lab 09/proforma.py` | Unchanged copy; fixture for the ABG $291.75 known answer. | `test_known_answer_lab09_abg_proforma` |
| `data/aci_sources.md` | `p1-final:source.md` | Unchanged copy; the ACI filing source log. | n/a |
| `data/prices.csv`, `data/rates_as_known.csv` | `p2-final:data/` | Unchanged at this checkpoint. | P2 tests |
| `app.py` | `p2-final:app.py` | Import changed from `engine` to `portfolio` (interim; rewritten later). | manual |
| `labs/` | `p2-final:labs/` | Unchanged (lab history, including the Week 13 robo-advisor). | n/a |

## Capstone repairs

| # | Repair | Files | Why | Retest |
|---|---|---|---|---|
| R1 | One risk-free rate, ERP and as-of date for both components (`market_inputs.py`, `data/market_as_known.csv`, frozen as known on 2026-10-16) | `market_inputs.py`, `corporate.py` (3 literals now read from the shared file), `portfolio.py` (`capstone_inputs()`) | P1 used DGS10 5.10% + ERP 4.14% (Oct 15/16); P2 used DGS10 5.28% and T-bill + ERP 4.00% (Oct 5). Evidence committed before the repair: `docs/evidence/interface-mismatch-before.md` | `tests/test_market_inputs.py`; $17.89 unchanged |
| R2 | Equity convention: equity return = DGS10 + beta x ERP on both sides (VT beta 1; ACI beta from P1) | `portfolio.py` (`Inputs.equity_base`, default `"DGS3MO"` keeps P2 behaviour) | Damodaran's ERP is measured over the 10-year bond; P2 added its ERP to the T-bill | `test_portfolio_capstone_inputs_use_one_equity_convention` |
| R3 | P2 re-baselined to the shared inputs: base mix 35/5/0/60 (PILOT) becomes 45/5/5/45 (rule output ALLOCATE) | none (result of R1-R2) | VT now rides on DGS10, so the T-bill -50 bp stress no longer moves equity and no longer swings 40 pts | Old P2 inputs and 35/5/0/60 kept as a pinned fixture: `test_known_answer_p2_base_mix_35_5_0_60` |
| R4 | Stress fixes: ERP stress is now +/-1 pt from base (was fixed 3%/5%); T-bill stress shifts the shared DGS3MO (was re-reading the P2 rates file) | `portfolio.py` (`_apply`, `STRESS_CASES`) | Without R4 the capstone T-bill stress would silently use a 2026-10-06 value | `test_tbill_stress_shifts_the_shared_value_not_the_old_p2_file`, `test_erp_stress_is_relative_to_base` |

Not reused: P1 `comps.py`, `app.ipynb`, `tools/`, P1 docs and PDFs (they stay at `p1-final`).
