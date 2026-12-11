# Capstone submission manifest

**AI use:** I used Claude (Anthropic, Claude Opus 5.5) to help write the code, tests and drafts, and Purdue GenAI Studio (model `gpt-oss:120b`) inside the system to read ACI's Q2 FY2026 earnings release. I also used a Claude chat (Claude Sonnet 5.5 and Claude Opus 5.5) to review the plan, check the form of my Locked record and drafts, and help with commands. The analysis and the decision are mine (Max Puntillo).
**Education only, not investment advice.**

Max Puntillo · FIN 43900 · Capstone: Integrated Financial Analysis System

Repository: https://github.com/mpuntillo33/TICKER-research/tree/CAPSTONE · Frozen tag: `capstone-final` (https://github.com/mpuntillo33/TICKER-research/tree/capstone-final) [MAX DECIDES: confirm after tagging]

| # | Item | Location | Status |
|---|---|---|---|
| 1 | Repository (public) | https://github.com/mpuntillo33/TICKER-research/tree/capstone-final | [MAX DECIDES: frozen at tag `capstone-final`] |
| 2 | README: decision, user, setup, map, sources, limitations | https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/README.md | Draft ready |
| 3 | Runnable source, dependencies, `.env.example` | [engine.py](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/engine.py), [app.py](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/app.py), [requirements.txt](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/requirements.txt), [.env.example](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/.env.example), [tests/](https://github.com/mpuntillo33/TICKER-research/tree/capstone-final/tests) | `pytest -q`: 85 passed; runs with no key (replay) |
| 4 | Visible executed output | [output/visible_output.md](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/output/visible_output.md), [output/locked_run.md](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/output/locked_run.md) | Inputs, as-of dates (market inputs as known 2026-10-16), AI status, state and rule outputs visible without running code |
| 5 | Decision memo | https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/docs/decision-memo.md | [MAX DECIDES: attached to Brightspace] |
| 6 | Validation and AI-use record, with the Locked Changed-Input Record | https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/docs/validation-and-ai-use.md; Locked record: [docs/locked-changed-input-record.md](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/docs/locked-changed-input-record.md) | Prediction commit `26979b2` (alone, before the run); run commit `831bd4a` (output/locked_run.md only); result commit `105c9ea` |
| 7 | Research evolution (Edition A/B) | — | Not submitted: Editions A and B are the student's own for the capstone (course ruling 2026-11-10) |
| 8 | Video 1: how I built it with AI, one tested AI output (max 6:00) | [MAX DECIDES: YouTube link] · [title] · [length] | [MAX DECIDES: Unlisted or Public; timestamp index] |
| 9 | Video 2: technical overview (max 10:00) | [MAX DECIDES: YouTube link] · [title] · [length] | [MAX DECIDES: Unlisted or Public; timestamp index] |
| 10 | Video 3: committee presentation, opens with the system running live (max 8:00) | [MAX DECIDES: YouTube link] · [title] · [length] | [MAX DECIDES: Unlisted or Public; timestamp index] |
| 11 | Corrected transcripts | [video 1](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/docs/transcript-video-1.txt), [video 2](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/docs/transcript-video-2.txt), [video 3](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/docs/transcript-video-3.txt) | [MAX DECIDES: placeholders until the videos are captioned and corrected] |
| 12 | Access confirmation | [MAX DECIDES: repository public; all three videos opened logged out on DATE] | [MAX DECIDES] |
| 13 | Launch-post draft | https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/docs/launch-post.md | Draft (publishing optional, not graded) |
| 14 | AI-component pointer | [ai_monitor.py](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/ai_monitor.py): `extract_triggers()` (live call, Purdue GenAI Studio `gpt-oss:120b`) and `validate_extraction()` (guard); prompt [prompts/aci_trigger_extraction.md](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/prompts/aci_trigger_extraction.md); saved response [data/ai_response_aci_q2fy2026.json](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/data/ai_response_aci_q2fy2026.json) | Validation evidence: [validation-and-ai-use.md](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/docs/validation-and-ai-use.md) sections 8-10; [tests/test_ai_monitor.py](https://github.com/mpuntillo33/TICKER-research/blob/capstone-final/tests/test_ai_monitor.py) |
