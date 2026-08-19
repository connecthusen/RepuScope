"""
Extractor agent — sends the raw review text to a Groq LLM and extracts:
- role: Job title and location
- rating: Float score (e.g. 5.0)
- date: Review date string (e.g. "03 Dec 2025")
- review_text: The complete, clean review message (consolidating all positive and negative feedback, excluding UI noise)
- sentiment: "positive" | "negative" | "neutral"
- confidence: Float score (0.0 to 1.0)
"""

import json
import re
import time
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from groq import Groq
from core.config import settings

client = Groq(api_key=settings.groq_api_key)

SYSTEM_PROMPT = """You are an expert at parsing and summarizing company reviews scraped from job portals like AmbitionBox.

Given raw review text (which contains noise like 'Work Details', 'Helpful', 'Share', salary/work ratings, etc.):
Extract the core review information and return ONLY strict JSON without markdown formatting or preamble.

Fields to extract:
- role: The employee's role/job title and location (e.g. "Software Developer in Bengaluru"). Exclude dates. Return null if not found.
- rating: Overall numeric rating as a float (e.g. 5.0). Return null if not found.
- date: Date when the review was posted (e.g. "03 Dec 2025"). Return null if not found.
- review_text: The complete, consolidated review message. Combine what the employee liked and disliked into clean sentences. Omit UI buttons, 'Work Details', 'Helpful', 'Share', and rating scales. If no text comment exists, return null.
- sentiment: Overall sentiment of the review. One of: "positive", "negative", "neutral".
  - positive: overall favorable experience, recommends the company
  - negative: overall unfavorable experience, complains or does not recommend
  - neutral: balanced or neutral tone without strong bias
- confidence: Your confidence in the sentiment classification (float between 0.0 and 1.0).

Return format (STRICT JSON only):
{
  "role": "...",
  "rating": 5.0,
  "date": "...",
  "review_text": "...",
  "sentiment": "positive",
  "confidence": 0.95
}"""


def _safe_parse_json(raw: str) -> dict | None:
    """Try to parse JSON from LLM response, handling markdown code blocks and minor syntax errors."""
    raw = raw.strip()
    raw = re.sub(r'^```(?:json)?\s*', '', raw, flags=re.IGNORECASE)
    raw = re.sub(r'\s*```$', '', raw)
    raw = raw.strip()

    cleaned = re.sub(r'(\d+(?:\.\d+)?)"\s*\}', r'\1}', raw)
    cleaned = re.sub(r',\s*\}', '}', cleaned)

    for attempt_str in (cleaned, raw):
        try:
            return json.loads(attempt_str)
        except (json.JSONDecodeError, ValueError):
            pass

    m = re.search(r'\{.*\}', cleaned, re.DOTALL)
    if m:
        try:
            candidate = m.group(0)
            candidate = re.sub(r'(\d+(?:\.\d+)?)"\s*\}', r'\1}', candidate)
            return json.loads(candidate)
        except Exception:
            pass

    fallback_res = {}
    patterns = {
        "role": r'"role"\s*:\s*(?:"([^"]*)"|null)',
        "rating": r'"rating"\s*:\s*(\d+(?:\.\d+)?)',
        "date": r'"date"\s*:\s*(?:"([^"]*)"|null)',
        "review_text": r'"review_text"\s*:\s*(?:"([^"]*)"|null)',
        "sentiment": r'"sentiment"\s*:\s*"([^"]+)"',
        "confidence": r'"confidence"\s*:\s*(\d+(?:\.\d+)?)',
    }
    found_any = False
    for k, pat in patterns.items():
        pm = re.search(pat, raw, re.IGNORECASE)
        if pm:
            val = pm.group(1)
            if val is not None and val.lower() != "null":
                fallback_res[k] = float(val) if k in ("rating", "confidence") else val
                found_any = True

    if found_any:
        return fallback_res

    return None


def _normalise(result: dict) -> dict:
    sentiment = str(result.get("sentiment", "neutral")).lower()
    if sentiment not in ("positive", "negative", "neutral"):
        sentiment = "neutral"

    try:
        confidence = float(result.get("confidence", 0.5))
    except (TypeError, ValueError):
        confidence = 0.5

    try:
        rating = float(result["rating"]) if result.get("rating") is not None else None
    except (TypeError, ValueError):
        rating = None

    def clean(val):
        if val is None:
            return None
        s = str(val).strip()
        return s if s and s.lower() not in ("none", "null", "n/a", "") else None

    return {
        "role": clean(result.get("role")),
        "rating": rating,
        "date": clean(result.get("date")),
        "review_text": clean(result.get("review_text")),
        "sentiment": sentiment,
        "confidence": confidence,
    }


_FALLBACK = {
    "role": None,
    "rating": None,
    "date": None,
    "review_text": None,
    "sentiment": "neutral",
    "confidence": 0.0,
}


def extract_review(raw_text: str) -> dict:
    if not raw_text or not raw_text.strip():
        return dict(_FALLBACK)

    prompt_text = raw_text.strip()[:1500]

    max_attempts = 4
    for attempt in range(max_attempts):
        try:
            response = client.chat.completions.create(
                model=settings.groq_model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt_text},
                ],
                temperature=0,
                max_tokens=400,
            )
            raw = response.choices[0].message.content.strip()
            result = _safe_parse_json(raw)
            if result:
                return _normalise(result)
            return dict(_FALLBACK)

        except Exception as e:
            err = str(e).lower()
            if ("rate_limit" in err or "429" in err) and attempt < max_attempts - 1:
                wait = 3 * (2 ** attempt)
                time.sleep(wait)
            else:
                return dict(_FALLBACK)

    return dict(_FALLBACK)
