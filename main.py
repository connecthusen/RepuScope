import argparse
import time
from core.config import settings
from core.schema import new_review
from storage.db import init_db, insert_review, update_review_fields, clear_db, count_reviews
from agents.scraper_agent import scrape_reviews
from agents.extractor_agent import extract_review
from agents.search_agent import resolve_company_url


def run(company: str, url: str = None, pages: str = None, reset_db: bool = False):
    init_db()

    if reset_db:
        print("[Database] Clearing existing records from the database...")
        clear_db()
        print("[Database] Database is now empty.")

    pages_to_fetch = pages if pages is not None else settings.max_pages

    # ── Step 1: Resolve URL ────────────────────────────────────────────────────
    if not url:
        print(f"[0/3] Resolving '{company}' URL via search_agent...")
        resolved = resolve_company_url(company)
        url = resolved["url"]
        if not resolved["verified"]:
            print(f"WARNING: Guessed URL: {url}")
        else:
            print(f"Resolved URL: {url}")

    # ── Step 2: Scrape raw reviews ─────────────────────────────────────────────
    print(f"[1/3] Scraping reviews for '{company}' from AmbitionBox (Pages: {pages_to_fetch}) ...")
    scraped_reviews = scrape_reviews(url, company, max_pages=pages_to_fetch)

    if not scraped_reviews:
        print("No reviews were scraped. Check if the URL is correct or if selectors need updating.")
        return

    # Store initial review placeholders
    print(f"\n[2/3] Storing {len(scraped_reviews)} scraped review(s) into database...")
    stored_items = []
    for item in scraped_reviews:
        review = new_review(
            company=company,
            role=item.get("role"),
            rating=item.get("rating"),
            date=item.get("date"),
            source=settings.source_name,
        )
        insert_review(review)
        # Attach raw_text, pros, cons in memory for extractor step
        review["raw_text"] = item.get("raw_text")
        review["pros"] = item.get("pros")
        review["cons"] = item.get("cons")
        stored_items.append(review)

    print(f"Successfully initialized {len(stored_items)} review(s) in SQLite DB.")

    # ── Step 3: LLM extraction — extract role, rating, date, review_text, sentiment ──
    print("\n[3/3] Extracting clean review text + classifying sentiments via Groq LLM...")
    sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}

    for i, review in enumerate(stored_items, 1):
        raw = review.get("raw_text", "")
        pros = review.get("pros")
        cons = review.get("cons")
        extracted = extract_review(raw, pros=pros, cons=cons)

        sentiment = extracted.get("sentiment", "neutral")
        confidence = extracted.get("confidence", 0.0)
        sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1

        update_review_fields(review["id"], {
            "role":        extracted.get("role")        or review.get("role"),
            "location":    extracted.get("location"),
            "rating":      extracted.get("rating")      or review.get("rating"),
            "date":        extracted.get("date")        or review.get("date"),
            "review_text": extracted.get("review_text"),
            "sentiment":   sentiment,
            "confidence":  confidence,
        })

        role_display = extracted.get("role") or review.get("role") or "Unknown Role"
        loc_display = f" ({extracted.get('location')})" if extracted.get("location") else ""
        print(
            f"  [{i}/{len(stored_items)}] {review['id'][:8]} "
            f"| {sentiment.upper()} ({confidence:.2f}) "
            f"| {role_display}{loc_display}"
        )

        time.sleep(0.3)

    total_in_db = count_reviews(company)
    print("\n" + "=" * 50)
    print(f"SUMMARY FOR '{company}':")
    print(f"Total reviews in DB: {total_in_db}")
    print(f"Sentiments: Positive: {sentiment_counts['positive']}, "
          f"Negative: {sentiment_counts['negative']}, Neutral: {sentiment_counts['neutral']}")
    print("=" * 50)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RepuScope — Company Review Scraper & Sentiment Analyzer")
    parser.add_argument("--url", required=False, default=None,
                        help="AmbitionBox company reviews page URL (optional)")
    parser.add_argument("--company", required=True,
                        help="Company name (e.g. 'Rooman Technologies')")
    parser.add_argument("--pages", required=False, default=None,
                        help="Number of pages to scrape (e.g. '2', '5', or 'all'). Defaults to MAX_PAGES.")
    parser.add_argument("--clear-db", action="store_true", default=False,
                        help="Empty the database before scraping")
    args = parser.parse_args()

    run(args.company, args.url, pages=args.pages, reset_db=args.clear_db)