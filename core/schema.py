import uuid
from datetime import datetime


def new_review(company, role=None, rating=None, review_text=None,
               date=None, sentiment=None, confidence=None, source="ambitionbox"):
    return {
        "id": str(uuid.uuid4()),
        "company": company,
        "role": role,
        "rating": rating,
        "review_text": review_text,
        "sentiment": sentiment,
        "confidence": confidence,
        "date": date,
        "source": source,
        "scraped_at": datetime.utcnow().isoformat()
    }