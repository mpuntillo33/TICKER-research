"""Capstone committee app: display only.

Every number comes from engine.build() and engine.report(); this file calculates nothing.
Runs with no API key: the AI component replays the saved response through the same guard.
Education only, not investment advice.
"""
import streamlit as st

import engine as E

st.set_page_config(page_title="ACI + reserve portfolio: integrated system", layout="wide")
st.title("Integrated financial analysis system: ACI and the $100m reserve")
st.markdown(
    "**AI use:** Built with Claude (Anthropic, Claude Opus 5.5), which helped write the code and drafts, "
    "and a Claude chat (Claude Sonnet 5.5 and Claude Opus 5.5) for plan review and commands. "
    "Inside the system, Purdue GenAI Studio reads ACI's earnings release and a code guard checks every value. "
    "The analysis and the decision are Max Puntillo's.  \n"
    "**Education only, not investment advice.**"
)

r = E.build()  # replay mode: the saved AI response goes through the guard again; no key needed
try:
    text = E.report(r)  # runs every interface check; stops loudly if a contract is broken
except E.InterfaceError as err:
    st.error(f"Interface check failed, so no result is shown: {err}")
    st.stop()

best = r["base_run"]["portfolios"]["Constrained lowest-risk mix"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Reserve rule output", r["action"])
c2.metric("ACI corporate state", r["state"])
c3.metric("ACI weight", f"{best['weights'].get('ACI', 0.0) * 100:.0f}%" if best else "n/a")
c4.metric("AI status", r["ai"].status)
st.caption(
    f"Market inputs frozen as known on {r['market']['as_of']} (stale; see limitation below). "
    f"AI model: {r['ai'].model or 'none'}; called {r['ai'].called_at or 'n/a'}. "
    "The two-part recommendation is the analyst's, in docs/decision-memo.md."
)
st.markdown(text[text.index("## As-of dates"):])
