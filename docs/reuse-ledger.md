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

Not reused: P1 `comps.py`, `app.ipynb`, `tools/`, P1 docs and PDFs (they stay at `p1-final`).
