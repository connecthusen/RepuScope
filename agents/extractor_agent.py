"""
Extractor agent — sends the raw review text to a Groq LLM and extracts:
- role: Job title / designation ONLY (e.g. "Software Developer", "Quality Analyst")
- location: City or branch location (e.g. "Bengaluru", "Mumbai", "Remote")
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

Given raw review text (which includes employee feedback such as Likes, Dislikes, work details, ratings, etc.):
Extract the core review information and return ONLY strict JSON without markdown formatting or preamble.

Fields to extract:
- role: The employee's exact job title / designation ONLY (e.g. "Software Developer", "Trainer", "Senior Quality Analyst", "Branch Manager"). Do NOT include location or dates in this field. Return null if not found.
- location: The city, state, or branch location where the employee worked (e.g. "Bengaluru", "Mumbai", "Hyderabad", "Delhi / NCR", "Remote"). Return null if not found.
- rating: Overall numeric rating as a float (e.g. 5.0). Return null if not found.
- date: Date when the review was posted (e.g. "03 Dec 2025"). Return null if not found.
- review_text: The complete review message. If both Likes and Dislikes are mentioned, combine BOTH into this single text separated clearly (e.g., "Likes: [likes feedback], Dislikes: [dislikes feedback]"). If only Likes or only Dislikes or general comment exists, include that. Omit UI buttons, 'Work Details', 'Helpful', 'Share', and rating scales. If no text comment exists at all, return null.
- sentiment: Overall sentiment classification of the WHOLE review taking BOTH likes and dislikes into account. One of: "positive", "negative", "neutral".
  - positive: overall favorable experience, employee is satisfied or recommends the company despite minor cons
  - negative: overall unfavorable experience, critical feedback, complains or dissatisfaction outweighs pros
  - neutral: balanced pros and cons, or neutral/factual feedback without clear leaning
- confidence: Your confidence in the sentiment classification (float between 0.0 and 1.0).

Return format (STRICT JSON only):
{
  "role": "...",
  "location": "...",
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
        "location": r'"location"\s*:\s*(?:"([^"]*)"|null)',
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
        "location": clean(result.get("location")),
        "rating": rating,
        "date": clean(result.get("date")),
        "review_text": clean(result.get("review_text")),
        "sentiment": sentiment,
        "confidence": confidence,
    }


_FALLBACK = {
    "role": None,
    "location": None,
    "rating": None,
    "date": None,
    "review_text": None,
    "sentiment": "neutral",
    "confidence": 0.0,
}


def extract_review(raw_text: str, pros: str = None, cons: str = None) -> dict:
    if (not raw_text or not raw_text.strip()) and not pros and not cons:
        return dict(_FALLBACK)

    # Build clear context including structured pros/cons if available
    context_parts = []
    if pros and str(pros).strip():
        context_parts.append(f"Likes / Pros: {str(pros).strip()}")
    if cons and str(cons).strip():
        context_parts.append(f"Dislikes / Cons: {str(cons).strip()}")
    if raw_text and str(raw_text).strip():
        context_parts.append(f"Card Raw Text:\n{str(raw_text).strip()}")

    prompt_text = "\n\n".join(context_parts)[:2000]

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
                max_tokens=450,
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
