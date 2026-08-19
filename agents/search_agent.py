"""
Search agent - takes a company name, returns the AmbitionBox reviews page URL.

AmbitionBox doesn't offer a public search API, so this uses two strategies:
1. Direct slug guess: AmbitionBox URLs generally follow
   https://www.ambitionbox.com/reviews/<company-slug>-reviews
   where <company-slug> is the lowercase, hyphenated company name.
2. Fallback: Google/Bing site-search for "site:ambitionbox.com <company> reviews"
   and take the first matching result (requires a search API/key - not wired
   up yet, stubbed below).

Phase 1 only needs strategy 1 (direct URL) since we're testing against a
known company. Strategy 2 becomes useful once this is wired into the
LangGraph orchestrator so the user can just type a company name.
"""

import re
import requests


def slugify(company_name: str) -> str:
    slug = company_name.strip().lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug)
    return slug


def guess_ambitionbox_url(company_name: str) -> str:
    slug = slugify(company_name)
    return f"https://www.ambitionbox.com/reviews/{slug}-reviews"


def verify_url_exists(url: str, timeout: int = 10) -> bool:
    """HEAD request to check the guessed URL actually resolves (not a 404)."""
    try:
        resp = requests.head(url, timeout=timeout, allow_redirects=True,
                              headers={"User-Agent": "Mozilla/5.0"})
        return resp.status_code == 200
    except requests.RequestException:
        return False


def resolve_company_url(company_name: str) -> dict:
    """
    Returns {"url": ..., "verified": bool}.
    If verified=False, the URL is a best guess and the user/scraper should
    confirm it manually before scraping.
    """
    url = guess_ambitionbox_url(company_name)
    verified = verify_url_exists(url)
    return {"url": url, "verified": verified}


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python search_agent.py \"Company Name\"")
        sys.exit(1)

    company = sys.argv[1]
    result = resolve_company_url(company)
    print(result)