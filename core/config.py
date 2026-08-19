"""
Central config for the project.

Loads .env, validates the Groq API key (presence + a live check against
the Groq API), and exposes all tunable settings in one place.

Import this FIRST in any entry point:
    from core.config import settings
"""

import os
import sys
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()  # reads .env in project root if present


@dataclass
class Settings:
    groq_api_key: str
    groq_model: str
    max_pages: str
    scrape_delay_seconds: float
    request_timeout_ms: int
    db_path: str
    source_name: str = "ambitionbox"

    def get_max_pages_int(self) -> int | None:
        """Returns int limit or None for 'all' pages."""
        if not self.max_pages or str(self.max_pages).strip().lower() in ("all", "0", "-1", "none"):
            return None
        try:
            val = int(self.max_pages)
            return val if val > 0 else None
        except ValueError:
            return 2


def _load_raw() -> Settings:
    return Settings(
        groq_api_key=os.environ.get("GROQ_API_KEY", ""),
        groq_model=os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b"),
        max_pages=os.environ.get("MAX_PAGES", "2"),
        scrape_delay_seconds=float(os.environ.get("SCRAPE_DELAY_SECONDS", "3")),
        request_timeout_ms=int(os.environ.get("REQUEST_TIMEOUT_MS", "30000")),
        db_path=os.environ.get("DB_PATH", "storage/reviews.db"),
    )


def validate_groq_key(api_key: str, live_check: bool = True) -> None:
    """Fail fast with a clear message if the key is missing or invalid."""
    if not api_key or api_key.strip() == "" or api_key == "your_groq_api_key_here":
        print("ERROR: GROQ_API_KEY is missing.")
        print("Create a .env file (copy .env.example) and set your key.")
        print("Get one at: https://console.groq.com/keys")
        sys.exit(1)

    if not api_key.startswith("gsk_"):
        print("WARNING: GROQ_API_KEY doesn't look like a typical Groq key "
              "(expected it to start with 'gsk_'). Continuing anyway.")

    if live_check:
        try:
            from groq import Groq
            client = Groq(api_key=api_key)
            # cheapest possible call to confirm the key actually works
            client.models.list()
        except Exception as e:
            print(f"ERROR: Groq API key failed validation: {e}")
            sys.exit(1)


def get_settings(live_check: bool = True) -> Settings:
    s = _load_raw()
    validate_groq_key(s.groq_api_key, live_check=live_check)
    return s


# Import-time singleton. Set VALIDATE_ON_IMPORT=0 to skip the live API
# check (useful for quick unit tests / DB-only scripts).
_should_validate_live = os.environ.get("VALIDATE_ON_IMPORT", "1") == "1"
settings = get_settings(live_check=_should_validate_live)