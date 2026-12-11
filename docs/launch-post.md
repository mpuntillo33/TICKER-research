# My stock model and my portfolio model disagreed, and the AI almost got blamed

**AI use:** I used Claude (Anthropic, Claude Opus 5.5) to help write the code and the first draft of this post, and Purdue GenAI Studio (model `gpt-oss:120b`) inside the system to read a company's earnings release. I also used a Claude chat (Claude Sonnet 5.5 and Claude Opus 5.5) to review the plan, check the form of my Locked record and drafts, and help with commands. The analysis and the decision are mine (Max Puntillo).
**Education only, not investment advice.**

*Draft for Substack. Capstone, FIN 43900 (AI Finance), Purdue.*

This semester I built two finance tools. The first was a discounted-cash-flow valuation of Albertsons (ACI), the grocery chain. The second was a portfolio app for a reserve fund that splits money among T-bills, Treasuries, corporate bonds and global stocks. For the capstone I had to make them talk to each other, and the first thing they did was disagree.

## Two models, two versions of the truth

The stock model said ACI was worth about **$17.89** a share in its base case, against a price of **$13.09**. Connecting them sounded easy: turn the valuation into an expected return and let the optimizer decide.

First I checked whether both models stood on the same ground. They didn't. Each used a "risk-free rate" and an equity risk premium, but not the same ones, and not as of the same date. The portfolio model added its equity premium to the T-bill rate. The valuation model added it to the 10-year Treasury, which is how the premium I used is actually measured.

Two models that each pass their own tests can still be inconsistent with each other. So before fixing anything, I wrote the mismatch down and committed it. Then I built one shared file of market inputs: one risk-free rate (**5.10%**), one equity premium (**4.14%**) and one as-of date (**2026-10-16**). Both sides read it, and the system stops if they ever disagree.

That fix moved the portfolio. My Project 2 answer had been a pilot at **35% bills / 5% Treasuries / 0% corporates / 60% stocks**. With consistent inputs, the same rules produce **45 / 5 / 5 / 45**, and the rule output changes from PILOT to ALLOCATE. I kept the old answer as a pinned test so the change can't hide.

## The handshake between the models

The connection is deliberately small. The valuation side sends three things: ACI's value gap, its beta, and a trigger state from rules I wrote in Project 1. The gap becomes a return by assuming it closes evenly over five years: ($17.89 / $13.09)^(1/5) - 1, about **6.45%** a year. Add the cost of equity, and ACI's expected return is **18.91%**, far above anything else in the portfolio.

So the optimizer wants it. Without a gate it would put **5%** of the reserve into ACI. But my Project 1 rules say "watch": there are not yet two consecutive quarters with identical sales excluding fuel >= 0% and margin >= 4.3%, and the company's turnaround plan doesn't yet put numbers on its cost savings. In this system the corporate verdict wins. ACI's cap is zero unless the state is "initiate", so the reserve holds **0%** ACI. Catching that contradiction is what the integration is for.

## Where the AI comes in

The trigger state depends on facts buried in ACI's quarterly earnings release: identical sales excluding fuel, adjusted EBITDA, the margin, the net debt ratio, and whether the company still gives an outlook. The wording changes every quarter, which makes this a job for a language model, not a regular expression. The system sends the release to Purdue's GenAI Studio and asks for each value together with a quote copied word for word from the release.

I don't trust that output on its own, so it goes through a guard written in plain code. Every quote must appear in the release. Every number must appear inside its own quote. The margin is recomputed from EBITDA and sales. Values must sit inside sensible bounds, and the guidance status must come from a fixed list. If anything fails, the facts are marked UNVERIFIED and ACI is held at zero. The trigger values cannot reach the investment decision any other way.

## The guard was wrong, not the AI

The first live response came back and the guard rejected it. The complaint was that net sales, **$18,894.7 million**, was "positive but its quote says decrease."

I checked the release. The model was right. The sentence reads: "Net sales and other revenue decreased 0.1% to $18,894.7 million." The word "decreased" describes the 0.1% change, not the dollar level. My sign rule was too crude: it fired whenever "decrease" appeared anywhere in a quote.

So I specified a narrower rule: apply the sign check only to fields that are changes, like identical sales, and not to levels like sales or EBITDA. Claude Code made the change and added tests for both cases, and the same saved response was replayed, unedited, through the corrected guard. It passed: identical sales **-0.8%**, adjusted EBITDA **$784.0 million**, margin **4.1%**, net debt ratio **2.42**, outlook withdrawn. The state is WATCH.

The lesson I'm taking from this capstone: validating AI also means validating the validator. A guard that fails closed for the wrong reason teaches you to stop reading its failures.

## What I'm recommending

I recommend holding ACI at 0% while it stays on WATCH and allocating the reserve BIL 45 / IEF 5 / LQD 5 / VT 45. I also recommend approving the system for this reserve, with the condition that approval takes effect only once the market inputs are refreshed to the decision date.

The biggest limit is time. Every market input is frozen as of October 16, 2026, so before any real money moved, all of it would need refreshing.

*Code, tests and the full validation record: https://github.com/mpuntillo33/TICKER-research/tree/capstone-final.*
