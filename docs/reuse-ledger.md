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

| R5 | `portfolio.py` takes ACI as a fifth candidate sleeve: risk from a single-index model (beta x VT + 25% idiosyncratic, disclosed assumption); ACI's return = DGS10 + beta x ERP + value-gap alpha; single-issuer 8% rule added to the mandate checks; math loops over the sleeves a mix holds instead of four fixed tickers | `portfolio.py` | P2 had no single-stock sleeve; ACI's own 2021-26 history is distorted by the 2022-24 merger arbitrage (same reason P1 rejected its raw beta) | `tests/test_interface.py`; P2 pinned tests unchanged |
| R6 | P1 monitoring triggers written as code (`corporate.trigger_state`), word for word from the P1 memo's trigger table | `corporate.py` | The P1 triggers were prose; the capstone needs them to set ACI's cap | `tests/test_interface.py` (Q2 facts give WATCH; each do-not-initiate trigger; every initiation condition) |
| R7 | WACC rebuilt from the shared inputs at the run's price and rounded to 0.1 pt as P1 did (7.67% gives 7.7%), instead of P1's fixed 7.7% driver | `engine.py` | So a shared-input or price change reaches ACI's value; the base case stays $17.89 | `test_end_to_end_capstone_baseline` |

New capstone files (not reused): `market_inputs.py`, `interface.py`, `engine.py`, `ai_monitor.py` (AI component: AI call = `extract_triggers()`, guard = `validate_extraction()`), `prompts/aci_trigger_extraction.md`, `.env.example`, `tests/test_market_inputs.py`, `tests/test_interface.py`, `tests/test_integration.py`, `tests/test_ai_monitor.py` (synthetic fixtures only, labeled as such). `output/visible_output.md` is now written by the capstone `engine.py` (it replaces P2's file of the same name).

## P2 carry-over, to be replaced

These files were Project 2's (preserved at `p2-final`). Status at the docs draft:

| File | Status |
|---|---|
| `docs/decision-memo.md` | Replaced: capstone draft with [MAX DECIDES] placeholders |
| `docs/validation-and-ai-use.md` | Replaced: capstone draft with [MAX DECIDES] placeholders |
| `docs/submission-manifest.md` | Replaced: capstone 14-row draft, video rows placeholders |
| `docs/transcript-video-1.txt` | Replaced with a placeholder |
| `docs/transcript-video-2.txt` | Replaced with a placeholder |
| `docs/transcript-video-3.txt` | Replaced with a placeholder |
| `output/changed-input.md` | Replaced with a placeholder pointing to `output/locked_run.md` |
| `README.md`, `app.py` | Replaced in checkpoint F (capstone README; display-only app that renders engine.report()) |

Not reused: P1 `comps.py`, `app.ipynb`, `tools/`, P1 docs and PDFs (they stay at `p1-final`).
