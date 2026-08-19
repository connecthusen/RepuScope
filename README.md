# RepuScope ⚡
> **See what the world says about your company.**  
> *AI-Powered Company Reputation Intelligence Engine & Sentiment Analytics Dashboard.*

---

## 📖 Overview
**RepuScope** is an automated reputation analysis system designed to scrape, clean, analyze, and visualize employee and customer reviews from portals like **AmbitionBox**.

It features an intelligent multi-agent pipeline:
1. **Search Agent (`search_agent.py`)**: Automatically resolves company names into verified AmbitionBox profile URLs.
2. **Scraper Agent (`scraper_agent.py`)**: Multi-page Playwright engine with anti-bot stealth mechanisms and dynamic page termination.
3. **Extractor Agent (`extractor_agent.py`)**: High-speed LLM engine that parses roles, ratings, dates, synthesizes clean review messages, and performs sentiment classification in a **single API pass**.
4. **Interactive Dashboard (`ui/app.py`)**: Dark-mode glassmorphism Streamlit UI offering deep analytics, sentiment breakdown charts, keyword frequency extraction, role rankings, and 1-click CSV export.

---

## 📂 Project Architecture

```text
RepuScope/
├── agents/
│   ├── extractor_agent.py     # Unified LLM field extraction & sentiment classification
│   ├── scraper_agent.py       # Playwright stealth scraper with multi-page pagination
│   └── search_agent.py        # AmbitionBox company URL resolver
│
├── core/
│   ├── config.py              # Application settings & environment configuration
│   └── schema.py              # Review dictionary model
│
├── storage/
│   ├── db.py                  # SQLite management operations
│   ├── reviews.db             # Local SQLite database
│   └── browser_profile/       # Persistent Chrome profile for bot mitigation
│
├── ui/
│   ├── app.py                 # Streamlit web dashboard
│   └── styles.py              # Glassmorphism dark mode CSS design system
│
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── main.py                    # Command-line interface & pipeline runner
├── requirements.txt           # Python package dependencies
└── Untitled.ipynb             # Quick pandas & SQLite query notebook
```

---

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/RepuScope.git
cd RepuScope
```

### 2. Create and Activate a Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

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
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Open `.env` and configure your settings:
```env
# Required: Groq API Key (https://console.groq.com/keys)
GROQ_API_KEY=gsk_your_groq_api_key_here

# LLM Model for extraction & classification
GROQ_MODEL=openai/gpt-oss-20b

# Default pages to scrape per company ("all" or a number e.g. 2, 5, 10)
MAX_PAGES=2
```

---

## 🚀 Usage

### 1. Launch the Streamlit Dashboard (Recommended)
```bash
streamlit run ui/app.py
```
Open your browser at `http://localhost:8501`. From the UI you can:
- Input any company name (e.g. *Rooman Technologies*, *TCS*, *Infosys*).
- Select page counts (`1`, `2`, `5`, `10`, or `all`).
- View real-time scraping progress and KPI metrics (NSS, Average Rating, Positive/Negative %).
- Explore Plotly visualizations (Sentiment Donut, Star Distribution, Top Roles, Keyword Trends).
- Filter, search, and export data to CSV.

### 2. Command Line Interface (CLI)
You can also run the scraper and extraction pipeline directly in your terminal:

```bash
# Scrape 2 pages for a company
python main.py --company "Rooman Technologies" --pages 2

# Scrape all available pages and wipe existing database first
python main.py --company "TCS" --pages all --clear-db

# Target a specific AmbitionBox URL directly
python main.py --company "Infosys" --url "https://www.ambitionbox.com/reviews/infosys-reviews" --pages 5
```

---

## 🗄️ Database Schema (`storage/reviews.db`)

| Column | Type | Description |
|---|---|---|
| `id` | `TEXT` | Unique Review UUID |
| `company` | `TEXT` | Company name |
| `role` | `TEXT` | Job title & location (e.g. `Software Developer in Bengaluru`) |
| `rating` | `REAL` | Star rating (e.g. `5.0`) |
| `review_text` | `TEXT` | Consolidated clean review message |
| `sentiment` | `TEXT` | Sentiment classification (`positive`, `negative`, `neutral`) |
| `confidence` | `REAL` | Model confidence score (0.0 to 1.0) |
| `date` | `TEXT` | Date of review posting |
| `source` | `TEXT` | Platform source (e.g. `ambitionbox`) |
| `scraped_at` | `TEXT` | UTC extraction timestamp |

---

## 🛡️ License
Distributed under the MIT License. Feel free to use and customize!
