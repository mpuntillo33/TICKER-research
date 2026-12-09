You are extracting facts from one company earnings release. Use only the text between <release> and </release>. Do not use outside knowledge and do not calculate anything.

Return one JSON object and nothing else (no prose, no code fences), with exactly these keys:

{
  "period": "<the fiscal quarter the release reports, as written in the release>",
  "net_sales_m": {"value": <number>, "quote": "<sentence or table text>"},
  "identical_sales_ex_fuel_pct": {"value": <number>, "quote": "<sentence or table text>"},
  "adj_ebitda_m": {"value": <number>, "quote": "<sentence or table text>"},
  "adj_ebitda_margin_pct": {"value": <number>, "quote": "<sentence or table text>"},
  "net_debt_ratio": {"value": <number>, "quote": "<sentence or table text>"},
  "guidance_status": {"value": "<one of: reaffirmed, raised, lowered, withdrawn, not_provided>", "quote": "<sentence>"}
}

Rules:
- net_sales_m: net sales and other revenue for the quarter, in USD millions.
- identical_sales_ex_fuel_pct: identical sales excluding fuel for the quarter, in percent. A decrease is negative (a 0.8% decrease is -0.8).
- adj_ebitda_m: Adjusted EBITDA for the quarter, in USD millions.
- adj_ebitda_margin_pct: Adjusted EBITDA as a percent of net sales and other revenue for the quarter, as stated in the release.
- net_debt_ratio: the net debt ratio (or net leverage ratio) the company reports, as a number such as 2.5.
- guidance_status: what the release says about the full-year outlook, chosen from the fixed list.
- Every "quote" must be copied exactly, character for character, from the release, and must contain the number it supports. Keep each quote short (one sentence or one table row).
- If a value is not stated in the release, return null for that field instead of guessing.

<release>
{source_text}
</release>
