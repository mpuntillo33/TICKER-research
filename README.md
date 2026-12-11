# Capstone: Integrated Financial Analysis System (ACI + reserve portfolio)

**AI use:** Built with Claude (Anthropic, Claude Opus 5.5), which helped write the code, tests and first drafts of the docs. Inside the system, Purdue GenAI Studio (`gpt-oss:120b`) reads ACI's Q2 FY2026 earnings release and returns the trigger facts; a code guard checks every value before it is used. I also used a Claude chat (Claude Sonnet 5.5 and Claude Opus 5.5) to review the plan, check the form of my Locked record and drafts, and help with commands. The analysis and the decision are mine (Max Puntillo). The full record is in [docs/validation-and-ai-use.md](docs/validation-and-ai-use.md).
**Education only, not investment advice.**

## The decision

**User:** the investment committee of a $100 million reserve (Project 2 mandate), which also holds a watch-list view on Albertsons Companies (ACI, Project 1).
**Asked:** (1) the action: the reserve mix and whether ACI may enter it, with conditions; (2) whether to approve, revise, defer or reject this system for decision use.
**How the components connect:** the corporate component (P1 DCF of ACI) sends ACI's value gap, beta and trigger state to the investment component (P2 reserve optimizer). ACI's cap is 0% unless P1's trigger rule says INITIATE, and never above the 8% single-issuer limit. Both components read one risk-free rate, ERP and as-of date from `data/market_as_known.csv`.

The executed result is in [output/visible_output.md](output/visible_output.md) and the recommendation in [docs/decision-memo.md](docs/decision-memo.md). You can read both without running any code.

## Run it (Windows PowerShell, Python 3.12)

```powershell
cd ~
git clone -b CAPSTONE https://github.com/mpuntillo33/TICKER-research.git capstone-app
cd capstone-app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python engine.py
streamlit run app.py
```

- Clone into a new folder name (here `capstone-app`). If that folder already exists, `git clone` stops and you would end up in an old copy.
- On the very first run Streamlit asks for an email address: leave it blank and **press Enter**. The browser then opens the app.
- **No API key is needed.** By default the AI component replays the saved response in `data/ai_response_aci_q2fy2026.json` through the same guard as a live call.
- If `Activate.ps1` is blocked, run `Set-ExecutionPolicy -Scope Process Bypass` first, or use `.\.venv\Scripts\python -m streamlit run app.py`.

Other commands:

```powershell
python engine.py --mutation-demo        # each cross-component check failing on purpose
python engine.py --aci-price NEW_PRICE   # one changed run (USD per share) -> output/locked_run.md (visible output untouched)
python ai_monitor.py --list-models      # needs a key in .env
python engine.py --live                 # live GenAI Studio call; needs a key in .env
```

For a live call, copy `.env.example` to `.env` and put your own Purdue GenAI Studio key after `GENAI_API_KEY=`. `.env` is gitignored; never commit it.

## Repository map

| Path | What it is |
|---|---|
| `engine.py` | Runs corporate -> interface -> investment, checks every cross-component contract, writes the visible output |
| `corporate.py` | ACI three-statement pro-forma and FCFF DCF, P1 trigger rule (from Project 1) |
| `portfolio.py` | Reserve mandate, optimizer, stress run, range and decision rules, with ACI as a fifth sleeve (from Project 2) |
| `interface.py` | The contract: value gap -> annual return (5-year horizon), beta, 25% idiosyncratic volatility, ACI cap |
| `market_inputs.py` | One risk-free rate, ERP, T-bill, Baa and ACI price, as known on 2026-10-16 |
| `ai_monitor.py` | AI component: `extract_triggers()` (live call) and `validate_extraction()` (guard); replay mode |
| `prompts/aci_trigger_extraction.md` | The exact prompt |
| `app.py` | Streamlit app; displays engine results only |
| `tests/` | Known answers ($17.89; P2 35/5/0/60), contract, cross-component, mutation and AI-guard tests |
| `data/` | Market inputs, ETF prices, ACI release text, saved AI response, ACI source log |
| `output/` | Visible executed output and the locked changed-input run |
| `docs/` | Memo, validation and AI-use record, reuse ledger, evidence, manifest, transcripts |
| `labs/` | Lab history (including the Week 13 robo-advisor and the Lab 09 fixture) |

Reused work is listed file by file in [docs/reuse-ledger.md](docs/reuse-ledger.md).

## Data sources

- **Rates and ERP:** FRED [DGS10](https://fred.stlouisfed.org/series/DGS10), [DGS3MO](https://fred.stlouisfed.org/series/DGS3MO), [BAA](https://fred.stlouisfed.org/series/BAA); Damodaran implied ERP (Sep 2026). Values, observation and as-known dates in `data/market_as_known.csv`.
- **ACI:** SEC EDGAR filings (FY2025 10-K, Q1 FY2026 10-Q, Q2 FY2026 earnings release 8-K of 2026-10-13); price $13.09, 2026-10-16 close. Source log: `data/aci_sources.md`.
- **ETF prices:** Yahoo Finance monthly adjusted closes for BIL, IEF, LQD and VT, Oct 2021 to Sep 2026.

## Known limitations

- **Stale inputs:** market inputs are frozen as known on 2026-10-16 and were not refreshed for the submission date. Re-run on current values before any money moves.
- The AI component reads one release (Q2 FY2026). P1's INITIATE rule needs two consecutive quarters and a quantified turnaround plan, so the system cannot reach INITIATE from this source; the turnaround-plan flag is an analyst fact, not extracted.
- If the guard rejects the AI response, the state is UNVERIFIED and ACI is held at 0%. The current status is shown at the top of the app and in the visible output.
- ACI risk uses a single-index model (beta x VT plus a 25% idiosyncratic volatility, an analyst assumption); ACI's worst 12-month loss counts only the beta x VT part.
- The 5-point weight grid makes ACI's effective maximum 5%, below the 8% issuer limit.
- The P2 result was re-baselined to the shared inputs; the old P2 inputs and result are kept as a pinned test.
