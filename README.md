# RepuScope ⚡

<div align="center">

<img src="logo.png" alt="RepuScope Logo" width="140" />

### **See what the world says about your company.**
*AI-Powered Company Reputation Intelligence Engine & Sentiment Analytics Dashboard*

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.42%2B-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Playwright](https://img.shields.io/badge/Playwright-Stealth-2EAD33.svg?logo=playwright&logoColor=white)](https://playwright.dev)
[![Groq](https://img.shields.io/badge/Groq-Llama%203%20%2F%20GPT--OSS-f55036.svg)](https://groq.com)
[![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75.svg?logo=plotly&logoColor=white)](https://plotly.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 📖 Overview

**RepuScope** is an end-to-end company reputation intelligence platform designed to scrape, clean, parse, and analyze employee & customer reviews from review portals like **AmbitionBox**.

Powered by **Playwright Stealth**, **Groq AI (Llama 3 / GPT-OSS)**, and a **Dark Glassmorphism Streamlit Dashboard**, RepuScope transforms unstructured review cards into actionable business insights, Net Sentiment Scores (NSS), location and role analytics, keyword trends, and interactive reports.

---

## ✨ Key Features

- 🔍 **Automated URL Resolution**: Intelligent company slug generator and URL resolver (`search_agent.py`) that matches corporate names directly to verified AmbitionBox profiles.
- 🛡️ **Playwright Stealth Scraping**: Multi-page scraper with persistent browser contexts, dynamic scrolling, bot challenge handling, and selective top-level card ID parsing (`scraper_agent.py`).
- ⚡ **High-Speed AI Extraction**: Single-pass Groq LLM agent (`extractor_agent.py`) that extracts clean job designations, cities/locations, star ratings, posting dates, synthesizes structured Likes & Dislikes into unified review text, and assigns sentiment labels (`positive`, `negative`, `neutral`) with confidence scores.
- 📊 **Executive Analytics Dashboard**:
  - **KPI Metrics**: Total Reviews, Star Rating Average, Net Sentiment Score (NSS), Positive/Negative/Neutral breakdown.
  - **Sentiment & Ratings**: Interactive Donut charts, Star Distribution histograms, and Sentiment vs. Rating stacked cross-tabulations.
  - **Role & Location Intelligence**: Top job titles, geographic hubs, average rating per city, and NLP-powered keyword frequency extraction.
  - **Confidence & Timeline Trends**: AI classification confidence distributions and review volume over time.
  - **Live Review Feed**: Real-time searchable feed with multi-sentiment filtering, role & location search, star rating sorting, and 1-click **CSV data export**.
- 🗄️ **Persistent Storage**: Local SQLite database engine with automatic schema migrations and backfill capabilities.

---

## 📂 System Architecture

```text
RepuScope/
├── agents/
│   ├── extractor_agent.py     # Groq LLM structured extraction & sentiment classification
│   ├── scraper_agent.py       # Playwright stealth multi-page scraper engine
│   └── search_agent.py        # AmbitionBox company profile URL resolver
│
├── core/
│   ├── config.py              # Environment configuration & Groq API key validation
│   └── schema.py              # Normalized review data dictionary model
│
├── storage/
│   ├── db.py                  # SQLite CRUD operations & auto-migrations
│   ├── reviews.db             # Local SQLite database
│   └── browser_profile/       # Persistent Chrome profile for bot mitigation
│
├── ui/
│   ├── app.py                 # Streamlit web dashboard with analytics & feed
│   └── styles.py              # Custom glassmorphism dark-mode CSS design system
│
├── .env.example               # Configuration template
├── .gitignore                 # Git ignore rules
├── logo.png                   # RepuScope official brand logo
├── main.py                    # Command-line interface & full pipeline runner
└── requirements.txt           # Python package dependencies
```

---

## 🔄 How the Pipeline Works

```mermaid
flowchart LR
    A[Company Name / URL] --> B[Search Agent]
    B --> C[Stealth Scraper Agent]
    C --> D[(SQLite DB: Raw Storage)]
    D --> E[Groq LLM Extractor Agent]
    E --> F[Field Parsing & Sentiment Classification]
    F --> G[(SQLite DB: Enriched Data)]
    G --> H[Streamlit Analytics Dashboard]
    G --> I[CSV Export]
```

1. **Input**: Enter a company name (e.g., `Rooman Technologies`, `TCS`, `Infosys`) or a direct AmbitionBox reviews URL.
2. **Resolve**: `search_agent.py` matches the company name to the AmbitionBox review endpoint.
3. **Scrape**: `scraper_agent.py` navigates through pages using Playwright with stealth techniques, extracting review cards, ratings, likes, and dislikes.
4. **Enrich**: `extractor_agent.py` feeds raw card text to Groq LLM to isolate exact roles, locations, dates, clean review summaries, and sentiment classification.
5. **Visualize**: `ui/app.py` renders real-time KPI metrics, Plotly interactive charts, keyword analytics, and a searchable review explorer.

---

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/RepuScope.git
cd RepuScope
```

### 2. Create and Activate a Virtual Environment
```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Windows (Command Prompt)
python -m venv .venv
.venv\Scripts\activate.bat

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies & Playwright Browsers
```bash
pip install -r requirements.txt
playwright install chromium
```

### 4. Configure Environment Variables
Copy `.env.example` to create your local `.env`:
```bash
# Windows
copy .env.example .env

# Linux / macOS
cp .env.example .env
```

Edit `.env` and provide your **Groq API Key**:
```env
# Required: Get your free API key at https://console.groq.com/keys
GROQ_API_KEY=gsk_your_groq_api_key_here

# Groq LLM Model (Default: openai/gpt-oss-20b or llama-3.3-70b-versatile)
GROQ_MODEL=openai/gpt-oss-20b

# Default pages to scrape per company ("all" or a number e.g. 2, 5, 10)
MAX_PAGES=2

# Delay between page requests in seconds (optional)
SCRAPE_DELAY_SECONDS=3
```

---

## 🚀 Running RepuScope

### Option A: Launch the Streamlit Web Dashboard (Recommended)

```bash
streamlit run ui/app.py
```
Open your browser at `http://localhost:8501`.

From the dashboard you can:
- Type any company name and click **"Start Scraping & AI Analysis"**.
- Monitor live progress bars and stage logs in real-time.
- Switch between **"All Companies"** or filter by specific companies stored in the database.
- Explore interactive charts (Donut sentiment, Star distributions, Top job roles, City breakdown, Confidence histograms).
- Search and filter reviews by keyword, role, location, or sentiment.
- Download the filtered data with **"Export Filtered Data to CSV"**.

---

### Option B: Run via Command Line Interface (CLI)

Run the full end-to-end pipeline directly from your terminal:

```bash
# 1. Scrape 2 pages for a company
python main.py --company "Rooman Technologies" --pages 2

# 2. Scrape all available pages for a company
python main.py --company "TCS" --pages all

# 3. Wipe existing database before scraping
python main.py --company "Infosys" --pages 5 --clear-db

# 4. Provide a direct AmbitionBox reviews URL
python main.py --company "Wipro" --url "https://www.ambitionbox.com/reviews/wipro-reviews" --pages 3
```

#### CLI Arguments Reference

| Argument | Type | Default | Description |
|---|---|---|---|
| `--company` | `str` | *Required* | Name of the target company (e.g. `"TCS"`, `"Rooman Technologies"`). |
| `--url` | `str` | `None` | Direct AmbitionBox review page URL (optional, resolved automatically if omitted). |
| `--pages` | `str` | `MAX_PAGES` (2) | Number of pages to scrape (e.g., `1`, `3`, `5`, or `'all'`). |
| `--clear-db` | `flag` | `False` | Reset the SQLite database before running the scraper. |

---

## 🗄️ Database Schema (`storage/reviews.db`)

RepuScope stores structured reviews in an embedded SQLite database table named `reviews`:

| Column | Data Type | Description | Example |
|---|---|---|---|
| `id` | `TEXT PRIMARY KEY` | Unique review identifier / UUID | `c5d1e4e2-9b2f-48e1-97a6-bc0f305f8842` |
| `company` | `TEXT` | Name of the company | `Rooman Technologies` |
| `role` | `TEXT` | Clean job designation | `Software Developer`, `Senior Trainer` |
| `location` | `TEXT` | City or branch location | `Bengaluru`, `Mumbai`, `Remote` |
| `rating` | `REAL` | Star rating score (1.0 to 5.0) | `4.5` |
| `review_text` | `TEXT` | Consolidated clean review message | `Likes: Great learning... Dislikes: Long hours...` |
| `sentiment` | `TEXT` | Sentiment classification | `positive`, `negative`, `neutral` |
| `confidence` | `REAL` | LLM sentiment confidence score | `0.95` |
| `date` | `TEXT` | Review posting date string | `15 Jan 2024` |
| `source` | `TEXT` | Source platform | `ambitionbox` |
| `scraped_at` | `TEXT` | ISO-8601 UTC extraction timestamp | `2026-08-20T17:30:00.000000` |

---

## 🛡️ Anti-Bot & Stealth Features

- **Persistent Browser Profile**: Stores cookies and session data in `storage/browser_profile/` across runs to prevent repetitive bot challenges.
- **Playwright-Stealth Injection**: Evasively patches JavaScript navigator and fingerprinting properties.
- **Challenge Detection**: Automatically detects Cloudflare / Turnstile challenges and allows grace periods for resolution.
- **Selector Robustness**: Scrapes top-level review container cards while ignoring nested like/dislike buttons and UI widgets.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE). Feel free to use, modify, and distribute it for personal and commercial projects.
