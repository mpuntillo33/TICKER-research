"""Load-bearing generative-AI component: read ACI's earnings release, extract the P1 trigger facts.

Education only, not investment advice.

Why AI: the release is prose plus tables whose wording changes from quarter to quarter; the code
cannot reliably find "identical sales excluding fuel" or judge whether the outlook was withdrawn.
Why a guard: the model can misread, mis-sign or invent. validate_extraction() is the only producer of
VerifiedFacts, and engine.py passes trigger values to corporate.trigger_state() only as VerifiedFacts.
Any guard failure gives UNVERIFIED, which holds ACI at 0%.

Modes
- replay (default): run the saved response in data/ through the guard. No key needed.
- live: call Purdue GenAI Studio, save the raw response with date and model id, then run the guard.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import unicodedata
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "data" / "aci_q2fy2026_release.txt"   # ACI Q2 FY2026 earnings release, 8-K Ex. 99.1, 2026-10-13
PROMPT = ROOT / "prompts" / "aci_trigger_extraction.md"
SAVED = ROOT / "data" / "ai_response_aci_q2fy2026.json"
ENV = ROOT / ".env"

ENDPOINT = "https://genai.rcac.purdue.edu/api/chat/completions"
MODELS_URL = "https://genai.rcac.purdue.edu/api/models"
MODEL = "gpt-oss:120b"   # pinned; the live run refuses to call if /api/models does not list it
TIMEOUT_S = 120
MAX_ATTEMPTS = 3
RETRY_WAIT_S = 4         # <= 20 requests per minute even with every retry

NUMERIC = ("net_sales_m", "identical_sales_ex_fuel_pct", "adj_ebitda_m", "adj_ebitda_margin_pct", "net_debt_ratio")
GUIDANCE = ("reaffirmed", "raised", "lowered", "withdrawn", "not_provided")
BOUNDS = {"net_sales_m": (5_000, 40_000), "identical_sales_ex_fuel_pct": (-20, 20), "adj_ebitda_m": (0, 10_000),
          "adj_ebitda_margin_pct": (0, 15), "net_debt_ratio": (0, 10)}
MARGIN_TOL_PTS = 0.05    # the release rounds the margin to 0.1 pt
NEGATIVE_WORDS = ("decrease", "decline", "down", "negative")
# Sign check applies only to changes/growth rates. Levels (sales, EBITDA, margin, leverage) are often quoted
# next to "decreased" describing their change (run 1: "decreased 0.1% to $18,894.7 million"); bounds keep them >= 0.
CHANGE_FIELDS = ("identical_sales_ex_fuel_pct",)


class VerifiedFacts(dict):
    """Trigger facts that passed every guard check. Only validate_extraction() creates these."""


@dataclass
class AIResult:
    status: str                     # LIVE, REPLAY or UNVERIFIED
    model: str | None = None
    called_at: str | None = None
    facts: list | None = None       # [VerifiedFacts] or None
    failures: list = field(default_factory=list)
    extraction: dict | None = None

    def line(self) -> str:
        if self.status == "UNVERIFIED":
            return "UNVERIFIED (guard failed or no response; ACI held at 0%): " + "; ".join(self.failures)
        how = "live call" if self.status == "LIVE" else "replay of the saved live response"
        return f"{self.status}: {how}, Purdue GenAI Studio model `{self.model}`, called {self.called_at}; guard passed."


# ---------- guard ----------

def norm(text: str) -> str:
    """NFKC, one kind of dash and space, collapsed whitespace: so a verbatim quote survives copy/paste."""
    t = unicodedata.normalize("NFKC", text)
    for ch in "‐‑‒–—−":
        t = t.replace(ch, "-")
    t = t.replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t).strip()


def _forms(value: float) -> set[str]:
    v = abs(value)
    forms = {f"{v:,.1f}", f"{v:.1f}", f"{v:,.2f}", f"{v:.2f}"}
    if float(v).is_integer():
        forms |= {f"{v:,.0f}", f"{v:.0f}"}
    return forms


def _number_in_quote(value: float, quote: str) -> bool:
    return any(re.search(rf"(?<![\d.,]){re.escape(f)}(?![\d])", quote) for f in _forms(value))


def _shown_negative(value: float, quote: str) -> bool:
    """A decrease word, or the number written as -0.8 or (0.8)."""
    if any(w in quote.lower() for w in NEGATIVE_WORDS):
        return True
    return any(re.search(rf"(?:-|\()\s*\$?{re.escape(f)}(?![\d])", quote) for f in _forms(value))


def validate_extraction(extraction, source_text: str):
    """Return (VerifiedFacts or None, failures). Checks: null response, schema, verbatim quote,
    value inside its quote (with sign), bounds, margin recomputed from EBITDA / sales, fixed guidance list."""
    if extraction is None:
        return None, ["Null response"]
    if not isinstance(extraction, dict):
        return None, ["Schema: response is not a JSON object"]
    failures = []
    for k in NUMERIC + ("guidance_status",):
        f = extraction.get(k)
        if not isinstance(f, dict) or not isinstance(f.get("quote"), str) or not f["quote"].strip():
            failures.append(f"Schema: {k} missing or has no quote")
        elif k in NUMERIC and (isinstance(f.get("value"), bool) or not isinstance(f.get("value"), (int, float))):
            failures.append(f"Schema: {k} value is not a number")
        elif k == "guidance_status" and not isinstance(f.get("value"), str):
            failures.append("Schema: guidance_status value is not text")
    if failures:
        return None, failures
    src = norm(source_text)
    for k in NUMERIC + ("guidance_status",):
        q = norm(extraction[k]["quote"])
        if q not in src:
            failures.append(f"Quote not in source: {k}")
    for k in NUMERIC:
        v, q = extraction[k]["value"], norm(extraction[k]["quote"])
        if not _number_in_quote(v, q):
            failures.append(f"Value not in its quote: {k} = {v}")
        elif k in CHANGE_FIELDS and v < 0 and not _shown_negative(v, q):
            failures.append(f"Sign: {k} is negative but its quote shows no decrease")
        elif k in CHANGE_FIELDS and v > 0 and any(w in q.lower() for w in ("decrease", "decline")):
            failures.append(f"Sign: {k} is positive but its quote says decrease")
        lo, hi = BOUNDS[k]
        if not lo <= v <= hi:
            failures.append(f"Out of bounds: {k} = {v} (allowed {lo} to {hi})")
    margin = extraction["adj_ebitda_m"]["value"] / extraction["net_sales_m"]["value"] * 100
    if abs(margin - extraction["adj_ebitda_margin_pct"]["value"]) > MARGIN_TOL_PTS:
        failures.append(f"Margin check: EBITDA / sales = {margin:.2f}% vs stated "
                        f"{extraction['adj_ebitda_margin_pct']['value']}%")
    if extraction["guidance_status"]["value"] not in GUIDANCE:
        failures.append(f"Guidance status not in fixed list: {extraction['guidance_status']['value']!r}")
    if failures:
        return None, failures
    return VerifiedFacts(
        period=str(extraction.get("period") or "latest quarter"),
        identical_sales_ex_fuel_pct=float(extraction["identical_sales_ex_fuel_pct"]["value"]),
        adj_ebitda_margin_pct=float(extraction["adj_ebitda_margin_pct"]["value"]),
        net_debt_ratio=float(extraction["net_debt_ratio"]["value"]),
        adj_ebitda_m=float(extraction["adj_ebitda_m"]["value"]),
        net_sales_m=float(extraction["net_sales_m"]["value"]),
        guidance_status=extraction["guidance_status"]["value"],
        # Analyst fact, not extracted: the Q2 release precedes the turnaround plan (due by the Q4 FY2026 call).
        turnaround_plan_quantified=False,
        quotes={k: extraction[k]["quote"] for k in NUMERIC + ("guidance_status",)},
    ), []


def source_hash(text: str) -> str:
    """Hash of the normalized text, so a Windows/Unix line-ending change on checkout does not break replay."""
    return hashlib.sha256(norm(text).encode("utf-8")).hexdigest()


def parse_content(content):
    """Model text -> dict, or None for a null/empty reply. Strips a code fence if the model adds one."""
    if content is None or not str(content).strip():
        return None
    t = str(content).strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        return "not JSON"


# ---------- live call ----------

def read_key() -> str:
    """GENAI_API_KEY from .env only. Never printed or logged."""
    if not ENV.exists():
        raise RuntimeError(".env not found; copy .env.example to .env and add GENAI_API_KEY.")
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("GENAI_API_KEY="):
            key = line.split("=", 1)[1].strip().strip('"').strip("'")
            if key:
                return key
    raise RuntimeError("GENAI_API_KEY is empty in .env.")


def _request(url, key, body=None):
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
        return r.status, json.loads(r.read().decode("utf-8") or "null")


def list_models() -> list[str]:
    _, data = _request(MODELS_URL, read_key())
    items = (data or {}).get("data", []) if isinstance(data, dict) else []
    return sorted(m.get("id") for m in items if isinstance(m, dict) and m.get("id"))


def build_prompt(source_text: str) -> str:
    return PROMPT.read_text(encoding="utf-8").replace("{source_text}", source_text)


def extract_triggers() -> dict:
    """One extraction call with retries; saves the raw response. Raises if every attempt fails."""
    key = read_key()
    if MODEL not in list_models():
        raise RuntimeError(f"Pinned model {MODEL!r} is not listed by /api/models; run --list-models and re-pin.")
    source = SOURCE.read_text(encoding="utf-8")
    body = {"model": MODEL, "temperature": 0, "stream": False,
            "messages": [{"role": "user", "content": build_prompt(source)}]}
    errors = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            status, data = _request(ENDPOINT, key, body)
            content = (data or {}).get("choices", [{}])[0].get("message", {}).get("content") if isinstance(data, dict) else None
            if data is None or content is None:
                raise ValueError("null response (rate limit or empty reply)")
            saved = {
                "called_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "model": MODEL, "endpoint": ENDPOINT, "temperature": 0, "attempt": attempt, "http_status": status,
                "prompt_file": PROMPT.relative_to(ROOT).as_posix(),
                "prompt_sha256": hashlib.sha256(PROMPT.read_bytes()).hexdigest(),
                "source_file": SOURCE.relative_to(ROOT).as_posix(),
                "source_sha256_normalized": source_hash(source),
                "content": content, "raw_response": data,
            }
            SAVED.write_text(json.dumps(saved, indent=2), encoding="utf-8")
            return saved
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError) as e:
            errors.append(f"attempt {attempt}: {type(e).__name__}: {e}")
            if attempt < MAX_ATTEMPTS:
                time.sleep(RETRY_WAIT_S)
    raise RuntimeError("Live call failed: " + " | ".join(errors))


# ---------- one entry point for the engine ----------

def run(mode: str = "replay", saved_path=SAVED, source_path=SOURCE) -> AIResult:
    """Never raises for a bad or missing response: anything short of a passed guard is UNVERIFIED."""
    try:
        source = Path(source_path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return AIResult("UNVERIFIED", failures=[f"Source text missing: {Path(source_path).name}"])
    if mode == "live":
        try:
            saved = extract_triggers()
        except RuntimeError as e:
            return AIResult("UNVERIFIED", model=MODEL, failures=[str(e)])
    else:
        try:
            saved = json.loads(Path(saved_path).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return AIResult("UNVERIFIED", failures=["No saved live response yet (run `python engine.py --live`)"])
        if saved.get("source_sha256_normalized") != source_hash(source):
            return AIResult("UNVERIFIED", model=saved.get("model"), called_at=saved.get("called_at"),
                            failures=["Saved response was made from a different source file"])
    extraction = parse_content(saved.get("content"))
    if extraction == "not JSON":
        facts, failures = None, ["Schema: response is not valid JSON"]
    else:
        facts, failures = validate_extraction(extraction, source)
    status = ("LIVE" if mode == "live" else "REPLAY") if facts else "UNVERIFIED"
    return AIResult(status, model=saved.get("model"), called_at=saved.get("called_at"),
                    facts=[facts] if facts else None, failures=failures,
                    extraction=extraction if isinstance(extraction, dict) else None)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="AI trigger extraction (education only).")
    ap.add_argument("--list-models", action="store_true", help="List model ids your key can use")
    a = ap.parse_args()
    if a.list_models:
        print("\n".join(list_models()))
