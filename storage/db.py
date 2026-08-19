import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "reviews.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS reviews (
    id TEXT PRIMARY KEY,
    company TEXT,
    role TEXT,
    rating REAL,
    review_text TEXT,
    sentiment TEXT,
    confidence REAL,
    date TEXT,
    source TEXT,
    scraped_at TEXT
);
"""


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute(SCHEMA)
    conn.commit()
    conn.close()


def insert_review(review: dict):
    conn = get_conn()
    conn.execute("""
        INSERT OR REPLACE INTO reviews
        (id, company, role, rating, review_text, sentiment, confidence, date, source, scraped_at)
        VALUES (:id, :company, :role, :rating, :review_text, :sentiment, :confidence, :date, :source, :scraped_at)
    """, review)
    conn.commit()
    conn.close()


def update_review_fields(review_id: str, fields: dict):
    """Update any subset of columns for a review in one call."""
    if not fields:
        return
    allowed = {"role", "rating", "date", "review_text", "sentiment", "confidence"}
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return
    set_clause = ", ".join(f"{col} = ?" for col in updates)
    values = list(updates.values()) + [review_id]
    conn = get_conn()
    conn.execute(f"UPDATE reviews SET {set_clause} WHERE id = ?", values)
    conn.commit()
    conn.close()


def clear_db():
    """Wipes all rows from the reviews table."""
    conn = get_conn()
    conn.execute("DELETE FROM reviews")
    conn.commit()
    conn.close()


def delete_reviews_by_company(company: str):
    """Deletes reviews for a specific company."""
    conn = get_conn()
    conn.execute("DELETE FROM reviews WHERE company = ?", (company,))
    conn.commit()
    conn.close()


def count_reviews(company: str = None) -> int:
    """Returns the count of stored reviews."""
    conn = get_conn()
    if company:
        row = conn.execute("SELECT COUNT(*) FROM reviews WHERE company = ?", (company,)).fetchone()
    else:
        row = conn.execute("SELECT COUNT(*) FROM reviews").fetchone()
    conn.close()
    return row[0] if row else 0


def get_reviews_by_company(company: str):
    conn = get_conn()
    rows = conn.execute("SELECT * FROM reviews WHERE company = ?", (company,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_reviews():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM reviews").fetchall()
    conn.close()
    return [dict(r) for r in rows]