import os
import sys
import re
import time
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

# Ensure project root is in sys.path when script is executed directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync
from core.config import settings

DEBUG_DUMP_HTML = os.environ.get("DEBUG_DUMP_HTML", "0") == "1"
DEBUG_HEADED = os.environ.get("DEBUG_HEADED") == "1"
PROFILE_DIR = os.path.join(os.path.dirname(__file__), "..", "storage", "browser_profile")

# Candidate selectors for review blocks.
# IMPORTANT: AmbitionBox review cards have IDs like 'review-12345'.
# Child elements inside cards also have IDs like 'review-12345-likes', 'review-12345-header'.
# The regex below matches ONLY top-level review IDs (digits/hashes only after 'review-').
CANDIDATE_REVIEW_SELECTORS = [
    "div[id^='review-']:not([id='review-null'])",
    "div[data-testid$='_Body']",
    "div[data-testid*='ReviewCard']",
    "div.companyReviewCard",
    "article[class*='review']",
    "div[class*='ReviewCard']",
    "div[class*='review-card']",
    "div.review",
]

# Matches only top-level review card IDs: 'review-123', 'review-abc123', NOT 'review-123-likes'
REVIEW_ID_RE = re.compile(r'^review-[a-zA-Z0-9]+$')


def _get_base_url(url: str) -> str:
    """Strip ?page query param to get clean base reviews url."""
    parsed = urlparse(url)
    qs = parse_qs(parsed.query)
    qs.pop("page", None)
    new_query = urlencode(qs, doseq=True)
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, new_query, parsed.fragment))


def _build_page_url(base_url: str, page_num: int) -> str:
    parsed = urlparse(base_url)
    qs = parse_qs(parsed.query)
    qs["page"] = [str(page_num)]
    new_query = urlencode(qs, doseq=True)
    return urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, new_query, parsed.fragment))


def _first_matching_selector(page):
    for sel in CANDIDATE_REVIEW_SELECTORS:
        try:
            loc = page.locator(sel)
            count = loc.count()
            if count > 0:
                first = loc.first
                first.scroll_into_view_if_needed()
                first_text = (first.inner_text() or first.text_content() or "").strip()
                if len(first_text) > 0:
                    return sel, count
        except Exception:
            continue
    return None, 0


def _is_bot_challenge(page) -> bool:
    """Accurately detect whether the page is currently stuck on a bot challenge."""
    try:
        title = (page.title() or "").lower()
        if any(sig in title for sig in [
            "just a moment", "attention required", "security check",
            "verify you are human", "captcha", "robot or human"
        ]):
            return True

        challenge_selectors = [
            "#challenge-running",
            "#cf-challenge-running",
            "#challenge-stage",
            "div#turnstile-wrapper",
            "iframe[src*='turnstile']",
            "iframe[src*='challenges.cloudflare']",
            "iframe[src*='recaptcha']",
            "#cf-please-wait",
        ]
        for c_sel in challenge_selectors:
            if page.locator(c_sel).count() > 0:
                return True

        body_text = page.locator("body").inner_text(timeout=2000).lower()
        if any(sig in body_text for sig in [
            "verify you are human",
            "checking your browser before accessing",
            "enable javascript and cookies to continue",
        ]):
            return True
    except Exception:
        pass
    return False


def _strip_label(text: str, label: str) -> str:
    """Strip a leading label like 'Likes\n' or 'Dislikes\n' from extracted element text."""
    if not text:
        return text
    # Remove the label word at the very start (case-insensitive), followed by optional whitespace
    cleaned = re.sub(rf'^{re.escape(label)}\s*', '', text, flags=re.IGNORECASE).strip()
    return cleaned if cleaned else None


def _parse_date_from_text(raw_text: str) -> str | None:
    """Try to extract a review date from raw text. E.g. 'on 22 Jan 2024' or 'Jan 22, 2024'."""
    if not raw_text:
        return None
    patterns = [
        r'on (\d{1,2}\s+\w+\s+\d{4})',          # 'on 22 Jan 2024'
        r'(\d{1,2}\s+\w+,?\s+\d{4})',           # '22 Jan, 2024'
        r'(\w+\s+\d{1,2},?\s+\d{4})',           # 'January 22, 2024'
        r'(\d{1,2}/\d{1,2}/\d{4})',             # '22/01/2024'
    ]
    for pattern in patterns:
        m = re.search(pattern, raw_text)
        if m:
            return m.group(1).strip()
    return None


def _extract_card_data(card, card_id: str, company_name: str, source_url: str) -> dict:
    """Extracts structured and raw text data from a single review card locator."""
    try:
        card.scroll_into_view_if_needed()
    except Exception:
        pass
    raw_text = ""
    try:
        raw_text = (card.inner_text() or card.text_content() or "").strip()
    except Exception:
        pass

    # ── Role / Job title ────────────────────────────────────────────────────
    role = None
    try:
        job_el = card.locator("[data-testid*='_JobProfileName']")
        if job_el.count() > 0:
            role = job_el.first.inner_text().strip() or None
    except Exception:
        pass

    # ── Likes / Pros ─────────────────────────────────────────────────────────
    # The _Likes element text includes the label 'Likes' on its first line.
    # We strip that prefix to get the actual review content.
    pros = None
    try:
        likes_el = card.locator("[data-testid*='_Likes']")
        if likes_el.count() > 0:
            raw_likes = likes_el.first.inner_text().strip()
            pros = _strip_label(raw_likes, "Likes")
    except Exception:
        pass

    # ── Dislikes / Cons ──────────────────────────────────────────────────────
    cons = None
    try:
        dislikes_el = card.locator("[data-testid*='_Dislikes']")
        if dislikes_el.count() > 0:
            raw_dislikes = dislikes_el.first.inner_text().strip()
            cons = _strip_label(raw_dislikes, "Dislikes")
    except Exception:
        pass

    # ── Rating ───────────────────────────────────────────────────────────────
    rating = None
    try:
        rating_el = card.locator("[data-testid*='_RatingRow']")
        if rating_el.count() > 0:
            rating_text = rating_el.first.inner_text().strip()
            m = re.search(r"(\d+(?:\.\d+)?)", rating_text)
            if m:
                rating = float(m.group(1))
    except Exception:
        pass
    # Fallback: first line of raw_text is often just the numeric rating
    if rating is None and raw_text:
        first_line = raw_text.split("\n")[0].strip()
        m = re.match(r"^(\d+(?:\.\d+)?)$", first_line)
        if m:
            rating = float(m.group(1))

    # ── Fallbacks from raw_text ───────────────────────────────────────────────
    if raw_text:
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

        # Role fallback: look for 'rated by ...' or 'current/former employee' line
        if not role:
            for idx, line in enumerate(lines):
                if any(kw in line.lower() for kw in ["current employee", "former employee", "rated by"]):
                    if "rated by" in line.lower():
                        role = line
                    elif idx > 0 and lines[idx - 1] not in ["Promotions", "Salary", "Work Satisfaction"]:
                        role = lines[idx - 1]
                    break

        # Pros fallback: extract text between 'Likes' and 'Dislikes' in raw
        if not pros:
            m = re.search(r'Likes\s*\n(.*?)(?=\n\s*Dislikes|\Z)', raw_text, re.DOTALL | re.IGNORECASE)
            if m:
                pros = m.group(1).strip() or None

        # Cons fallback: extract text after 'Dislikes'
        if not cons:
            m = re.search(
                r'Dislikes\s*\n(.*?)(?=\n\s*(?:Job Security|Work-Life Balance|Was this review|Share|\Z))',
                raw_text, re.DOTALL | re.IGNORECASE
            )
            if m:
                cons = m.group(1).strip() or None

    # ── Date ─────────────────────────────────────────────────────────────────
    date = _parse_date_from_text(raw_text)

    # ── Clean role text ───────────────────────────────────────────────────────
    # Role often looks like: 'rated by a Software Developer in Bengaluru on 22 Jan 2024'
    # Strip the date part from the role so it's clean.
    if role:
        role = re.sub(r'\s+on\s+\d{1,2}\s+\w+\s+\d{4}.*', '', role).strip()
        role = re.sub(r'^rated by (a |an )?', '', role, flags=re.IGNORECASE).strip()

    return {
        "id": card_id,
        "company": company_name,
        "role": role,
        "rating": rating,
        "pros": pros,
        "cons": cons,
        "date": date,
        "raw_text": raw_text,
        "source_url": source_url,
    }


def scrape_reviews(url: str, company_name: str, max_pages: int | str = None) -> list[dict]:
    """
    Scrapes reviews across multiple pages from AmbitionBox.
    - If max_pages is None, 'all', 0, or -1: scrapes all available pages until no more exist.
    - Otherwise scrapes up to max_pages.
    """
    os.makedirs(PROFILE_DIR, exist_ok=True)

    # Determine max pages limit
    if max_pages is None:
        max_pages_limit = settings.get_max_pages_int()
    elif isinstance(max_pages, str) and max_pages.strip().lower() in ("all", "0", "-1", "none"):
        max_pages_limit = None
    else:
        try:
            val = int(max_pages)
            max_pages_limit = val if val > 0 else None
        except ValueError:
            max_pages_limit = None

    base_url = _get_base_url(url)
    all_reviews: list[dict] = []
    seen_ids: set[str] = set()

    with sync_playwright() as p:
        context_kwargs = dict(
            headless=not DEBUG_HEADED,
            viewport={"width": 1366, "height": 768},
            locale="en-IN",
            timezone_id="Asia/Kolkata",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
            args=[
                "--disable-http2",
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
            ],
        )
        try:
            context = p.chromium.launch_persistent_context(
                PROFILE_DIR, channel="chrome", **context_kwargs
            )
        except Exception:
            context = p.chromium.launch_persistent_context(PROFILE_DIR, **context_kwargs)

        page = context.pages[0] if context.pages else context.new_page()
        stealth_sync(page)

        page_num = 1
        while True:
            if max_pages_limit is not None and page_num > max_pages_limit:
                print(f"Reached specified limit of {max_pages_limit} page(s).")
                break

            target_url = _build_page_url(base_url, page_num)
            print(f"[Page {page_num}] Navigating to: {target_url}")

            try:
                page.goto(target_url, timeout=45000, wait_until="domcontentloaded")
            except Exception as e:
                print(f"[Page {page_num}] Navigation error: {e}")
                break

            page.wait_for_timeout(2000)

            # Check bot challenges
            if _is_bot_challenge(page):
                print(f"[Page {page_num}] Bot challenge detected, waiting to resolve...")
                page.wait_for_timeout(7000)
                if _is_bot_challenge(page):
                    print(f"[Page {page_num}] Still stuck on bot challenge. Halting scraping.")
                    page.screenshot(path="last_run_screenshot.png")
                    break

            # Scroll down to hydrate reviews
            page.evaluate("window.scrollBy(0, 600)")
            page.wait_for_timeout(1000)

            page.screenshot(path="last_run_screenshot.png")
            if DEBUG_DUMP_HTML:
                with open(f"page_{page_num}_dump.html", "w", encoding="utf-8") as f:
                    f.write(page.content())

            # Find all candidate review elements
            all_els = page.locator("div[id^='review-']:not([id='review-null'])")
            total_els = all_els.count()
            if total_els == 0:
                print(f"[Page {page_num}] No review cards found. End of available pages reached.")
                break

            print(f"[Page {page_num}] Found {total_els} review element(s).")

            # Filter to top-level review cards only (e.g. 'review-abc123', NOT 'review-abc123-likes')
            page_reviews_added = 0
            for i in range(total_els):
                card = all_els.nth(i)
                try:
                    card_id = card.get_attribute("id") or ""
                except Exception:
                    continue

                # Skip sub-elements: only accept IDs matching 'review-<alphanum>' exactly
                if not REVIEW_ID_RE.match(card_id):
                    continue

                # Skip already seen
                if card_id in seen_ids:
                    continue

                data = _extract_card_data(card, card_id, company_name, target_url)

                # Skip empty cards (no review content at all)
                raw = data.get("raw_text", "")
                if not raw or len(raw) < 20:
                    continue

                # Must have at least one meaningful field
                if not any([data.get("pros"), data.get("cons"), data.get("rating")]):
                    continue

                seen_ids.add(card_id)
                all_reviews.append(data)
                page_reviews_added += 1

            print(f"[Page {page_num}] Successfully extracted {page_reviews_added} new review(s). (Total so far: {len(all_reviews)})")

            if page_reviews_added == 0:
                print(f"[Page {page_num}] No new unique reviews found on this page. Stopping pagination.")
                break

            page_num += 1
            if settings.scrape_delay_seconds > 0:
                time.sleep(settings.scrape_delay_seconds)

        context.close()

    print(f"\nScraping complete. Total unique reviews collected: {len(all_reviews)}")
    return all_reviews


def scrape_single_review(url: str, company_name: str) -> dict | None:
    """Scrapes a single review (Phase 1 legacy compatibility)."""
    reviews = scrape_reviews(url, company_name, max_pages=1)
    return reviews[0] if reviews else None


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="AmbitionBox Multi-Page Review Scraper")
    parser.add_argument("url", nargs="?", default="https://www.ambitionbox.com/reviews/rooman-technologies-reviews", help="Company reviews page URL")
    parser.add_argument("company", nargs="?", default="Rooman Technologies", help="Company name")
    parser.add_argument("--pages", required=False, default=None, help="Number of pages to scrape (e.g. 2, 5, or 'all')")
    args = parser.parse_args()

    pages = args.pages if args.pages is not None else settings.max_pages
    print(f"Starting scraper for '{args.company}' (Pages: {pages}) ...")
    results = scrape_reviews(args.url, args.company, max_pages=pages)

    print(f"\n--- COLLECTED {len(results)} REVIEWS ---")
    for i, r in enumerate(results[:3], 1):
        print(f"\n[Review #{i}] ID: {r['id']} | Rating: {r['rating']} | Role: {r['role']}")
        print(f"Likes: {r['pros']}")
        print(f"Dislikes: {r['cons']}")
        print(f"Raw snippet: {r['raw_text'][:150]}...")