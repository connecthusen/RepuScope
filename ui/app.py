import os
import sys
import time
import re
import base64
import html as html_mod
from collections import Counter
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Add project root to sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.config import settings
from core.schema import new_review
from storage.db import (
    init_db, get_all_reviews, get_reviews_by_company,
    clear_db, count_reviews, insert_review, update_review_fields
)
from agents.scraper_agent import scrape_reviews
from agents.extractor_agent import extract_review
from agents.search_agent import resolve_company_url
from ui.styles import CUSTOM_CSS

# Locate logo icon for page favicon & branding
_logo_candidates = ["logo.png", "RepuScope.png"]
_logo_icon_path = None
for _c in _logo_candidates:
    _p = os.path.join(PROJECT_ROOT, _c)
    if os.path.exists(_p):
        _logo_icon_path = _p
        break

# ─── PAGE CONFIG (Favicon set to official logo) ─────────────────────────────
st.set_page_config(
    page_title="RepuScope | See what the world says about your company",
    page_icon=_logo_icon_path if _logo_icon_path else "⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
init_db()

# Common stopwords for keyword analytics
STOPWORDS = {
    "the", "and", "a", "an", "in", "on", "of", "to", "for", "is", "was", "with",
    "at", "by", "from", "as", "it", "that", "this", "are", "be", "have", "has",
    "had", "good", "very", "all", "so", "but", "not", "or", "if", "my", "i", "we",
    "work", "company", "rooman", "job", "environment", "place", "culture", "working",
    "employee", "employees", "experienced", "time", "management", "years", "year"
}


def run_pipeline_with_progress(company: str, url: str | None, max_pages: int | str, clear_before: bool, progress_bar, status_text):
    """Executes the extraction pipeline with live UI progress feedback."""
    if clear_before:
        status_text.markdown("🧹 **Clearing existing database records...**")
        clear_db()
        time.sleep(0.3)

    progress_bar.progress(10)

    # Step 1: URL Resolution
    if not url:
        status_text.markdown(f"🔍 **[1/3] Resolving URL for `{company}`...**")
        resolved = resolve_company_url(company)
        url = resolved["url"]
    
    progress_bar.progress(25)
    status_text.markdown(f"🌐 **[2/3] Scraping reviews from AmbitionBox (Pages: {max_pages})...**")

    # Step 2: Scrape Raw Reviews
    scraped_reviews = scrape_reviews(url, company, max_pages=max_pages)
    if not scraped_reviews:
        status_text.error("❌ No reviews found or unable to scrape the target company.")
        return False

    progress_bar.progress(50)
    status_text.markdown(f"💾 **Storing {len(scraped_reviews)} review placeholders into SQLite...**")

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
        review["raw_text"] = item.get("raw_text")
        review["pros"] = item.get("pros")
        review["cons"] = item.get("cons")
        stored_items.append(review)

    # Step 3: LLM Extraction & Sentiment Classification
    total_reviews = len(stored_items)
    for i, review in enumerate(stored_items, 1):
        percent = int(50 + (i / total_reviews) * 48)
        progress_bar.progress(min(percent, 98))
        status_text.markdown(f"🤖 **[3/3] AI Extracting fields & sentiment ({i}/{total_reviews})...**")

        raw = review.get("raw_text", "")
        pros = review.get("pros")
        cons = review.get("cons")
        extracted = extract_review(raw, pros=pros, cons=cons)

        update_review_fields(review["id"], {
            "role": extracted.get("role") or review.get("role"),
            "location": extracted.get("location"),
            "rating": extracted.get("rating") or review.get("rating"),
            "date": extracted.get("date") or review.get("date"),
            "review_text": extracted.get("review_text"),
            "sentiment": extracted.get("sentiment", "neutral"),
            "confidence": extracted.get("confidence", 0.0),
        })
        time.sleep(0.15)

    progress_bar.progress(100)
    status_text.success(f"🎉 Successfully scraped & analyzed **{total_reviews}** reviews for **{company}**!")
    return True


# ─── SIDEBAR CONTROLS ────────────────────────────────────────────────────────
with st.sidebar:
    if _logo_icon_path and os.path.exists(_logo_icon_path):
        _sb_b64 = ""
        with open(_logo_icon_path, "rb") as _f:
            _sb_b64 = base64.b64encode(_f.read()).decode()
        if _sb_b64:
            st.markdown(f'''
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:1.1rem;padding-bottom:0.7rem;border-bottom:1px solid rgba(59,130,246,0.18);">
                <img src="data:image/png;base64,{_sb_b64}" style="height:36px;width:auto;object-fit:contain;" alt="RepuScope">
                <span style="font-family:'Manrope',sans-serif;font-weight:900;font-size:1.3rem;letter-spacing:-0.03em;">
                    <span style="color:#FFFFFF;">Repu</span><span style="color:#1D72FE;">Scope</span>
                </span>
            </div>
            ''', unsafe_allow_html=True)

    st.markdown("### ⚙️ Scraper Controls")
    
    company_input = st.text_input("🏢 Company Name", value="Rooman Technologies", placeholder="e.g. TCS, Infosys, Wipro")
    custom_url = st.text_input("🔗 Custom AmbitionBox URL (Optional)", value="", placeholder="https://www.ambitionbox.com/reviews/...")
    
    page_option = st.selectbox(
        "📄 Pages to Scrape",
        options=["1", "2", "3", "5", "10", "all"],
        index=1,
        help="Scrape a fixed number of pages or 'all' available."
    )

    clear_db_checkbox = st.checkbox("🧹 Empty DB before scraping", value=False)
    
    st.markdown("---")
    scrape_btn = st.button("🚀 Start Scraping & AI Analysis", use_container_width=True)
    
    st.markdown("---")
    st.markdown("### 🗄️ Database Management")
    if st.button("🗑️ Wipe All Database Data", use_container_width=True):
        clear_db()
        st.success("Database wiped successfully!")
        st.rerun()

    # Active Filter
    all_db_data = get_all_reviews()
    companies = sorted(list(set(r["company"] for r in all_db_data if r.get("company"))))
    
    st.markdown("---")
    st.markdown("### 🎯 Dashboard Filter")
    selected_company_filter = st.selectbox("View Company", options=["All Companies"] + companies)


# ─── BRAND HEADER (Logo Symbol + Custom Typography) ────────────────────────
_logo_candidates = ["logo.png", "RepuScope.png"]
_logo_path = None
for _c in _logo_candidates:
    _p = os.path.join(PROJECT_ROOT, _c)
    if os.path.exists(_p):
        _logo_path = _p
        break

_logo_b64 = ""
if _logo_path and os.path.exists(_logo_path):
    with open(_logo_path, "rb") as _f:
        _logo_b64 = base64.b64encode(_f.read()).decode()

_logo_img = (
    f'<img src="data:image/png;base64,{_logo_b64}" '
    'style="height:80px;width:auto;object-fit:contain;filter:drop-shadow(0 6px 18px rgba(37,99,235,0.4));display:block;" '
    'alt="RepuScope Logo">'
    if _logo_b64 else ""
)

st.markdown(f'''
<div style="display:flex;align-items:center;gap:20px;margin-top:0.2rem;margin-bottom:1.6rem;">
    {_logo_img}
    <div>
        <div class="brand-title"><span class="brand-title-repu">Repu</span><span class="brand-title-scope">Scope</span></div>
        <div class="brand-tagline">See what the world says about your company.</div>
    </div>
</div>
''', unsafe_allow_html=True)

# Run Scraper if button clicked
if scrape_btn:
    if not company_input.strip():
        st.error("Please provide a valid company name.")
    else:
        prog_bar = st.progress(0)
        stat_text = st.empty()
        
        pages_val = page_option if page_option == "all" else int(page_option)
        url_arg = custom_url.strip() if custom_url.strip() else None
        
        success = run_pipeline_with_progress(
            company=company_input.strip(),
            url=url_arg,
            max_pages=pages_val,
            clear_before=clear_db_checkbox,
            progress_bar=prog_bar,
            status_text=stat_text
        )
        if success:
            time.sleep(1)
            st.rerun()

# ─── DATA LOADING ────────────────────────────────────────────────────────────
reviews_list = get_all_reviews() if selected_company_filter == "All Companies" else get_reviews_by_company(selected_company_filter)
df = pd.DataFrame(reviews_list)

if df.empty:
    st.info("💡 **No reviews found in database.** Use the sidebar to enter a company name and click **'Start Scraping & AI Analysis'** to begin!")
else:
    # Ensure standard types
    if "rating" in df.columns:
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    if "confidence" in df.columns:
        df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce")

    # Metrics
    total_count = len(df)
    avg_rating = df["rating"].dropna().mean() if "rating" in df.columns and not df["rating"].dropna().empty else 0.0
    
    pos_count = len(df[df["sentiment"] == "positive"])
    neg_count = len(df[df["sentiment"] == "negative"])
    neu_count = len(df[df["sentiment"] == "neutral"])

    pos_pct = (pos_count / total_count * 100) if total_count else 0
    neg_pct = (neg_count / total_count * 100) if total_count else 0
    neu_pct = (neu_count / total_count * 100) if total_count else 0

    # Net Sentiment Score (NSS = % Positive - % Negative)
    nss_score = pos_pct - neg_pct

    # ── 1. KPI Metric Badges ──────────────────────────────────────────────────
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Total Reviews</div>
                <div class="metric-value">{total_count}</div>
            </div>
        ''', unsafe_allow_html=True)
    with c2:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Avg Rating</div>
                <div class="metric-value" style="color: #FBBF24;">{avg_rating:.1f} ★</div>
            </div>
        ''', unsafe_allow_html=True)
    with c3:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Net Sentiment (NSS)</div>
                <div class="metric-value" style="color: {'#34D399' if nss_score >= 0 else '#F87171'};">{nss_score:+.0f}</div>
            </div>
        ''', unsafe_allow_html=True)
    with c4:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Positive %</div>
                <div class="metric-value" style="color: #34D399;">{pos_pct:.0f}%</div>
            </div>
        ''', unsafe_allow_html=True)
    with c5:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Negative %</div>
                <div class="metric-value" style="color: #F87171;">{neg_pct:.0f}%</div>
            </div>
        ''', unsafe_allow_html=True)
    with c6:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Neutral %</div>
                <div class="metric-value" style="color: #D1D5DB;">{neu_pct:.0f}%</div>
            </div>
        ''', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 2. Tabbed Analytics & Visualizations ──────────────────────────────────
    tab_overview, tab_roles, tab_trends, tab_feed = st.tabs([
        "📊 Sentiment & Rating Analysis",
        "👥 Role & Location Analytics",
        "📈 Time & Confidence Trends",
        "💬 Live Review Explorer"
    ])

    with tab_overview:
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.markdown("#### 🍩 Sentiment Distribution")
            sentiment_df = pd.DataFrame({
                "Sentiment": ["Positive", "Negative", "Neutral"],
                "Count": [pos_count, neg_count, neu_count]
            })
            fig_donut = px.pie(
                sentiment_df,
                values="Count",
                names="Sentiment",
                hole=0.6,
                color="Sentiment",
                color_discrete_map={"Positive": "#10B981", "Negative": "#EF4444", "Neutral": "#9CA3AF"}
            )
            fig_donut.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F3F4F6",
                margin=dict(t=10, b=10, l=10, r=10),
                height=320
            )
            st.plotly_chart(fig_donut, use_container_width=True)

        with col_g2:
            st.markdown("#### ⭐ Rating Score Distribution")
            rating_counts = df["rating"].value_counts().reset_index()
            rating_counts.columns = ["Rating", "Count"]
            rating_counts = rating_counts.sort_values(by="Rating")
            fig_bar = px.bar(
                rating_counts,
                x="Rating",
                y="Count",
                text="Count",
                color="Count",
                color_continuous_scale="Viridis"
            )
            fig_bar.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F3F4F6",
                xaxis=dict(tickmode="linear", tick0=1, dtick=1),
                margin=dict(t=10, b=10, l=10, r=10),
                height=320
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("#### 🔄 Sentiment vs Rating Correlation")
        cross_tab = pd.crosstab(df["rating"], df["sentiment"]).reset_index()
        fig_cross = px.bar(
            cross_tab,
            x="rating",
            y=["positive", "neutral", "negative"] if all(c in cross_tab.columns for c in ["positive", "neutral", "negative"]) else cross_tab.columns[1:],
            barmode="stack",
            color_discrete_map={"positive": "#10B981", "negative": "#EF4444", "neutral": "#9CA3AF"},
            labels={"value": "Number of Reviews", "rating": "Star Rating"}
        )
        fig_cross.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#F3F4F6",
            margin=dict(t=10, b=10, l=10, r=10),
            height=280
        )
        st.plotly_chart(fig_cross, use_container_width=True)

    with tab_roles:
        col_role, col_loc = st.columns(2)

        with col_role:
            st.markdown("#### 🏢 Top Job Roles")
            if "role" in df.columns and not df["role"].dropna().empty:
                role_counts = df["role"].dropna().value_counts().head(10).reset_index()
                role_counts.columns = ["Job Title", "Count"]

                fig_roles = px.bar(
                    role_counts,
                    x="Count",
                    y="Job Title",
                    orientation="h",
                    color="Count",
                    color_continuous_scale="Blues",
                    text="Count"
                )
                fig_roles.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#F3F4F6",
                    yaxis=dict(autorange="reversed"),
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=360
                )
                st.plotly_chart(fig_roles, use_container_width=True)
            else:
                st.info("No specific role data available.")

        with col_loc:
            st.markdown("#### 📍 Top Locations / Cities")
            if "location" in df.columns and not df["location"].dropna().empty:
                loc_counts = df["location"].dropna().value_counts().head(10).reset_index()
                loc_counts.columns = ["Location", "Count"]

                fig_loc = px.bar(
                    loc_counts,
                    x="Count",
                    y="Location",
                    orientation="h",
                    color="Count",
                    color_continuous_scale="Purples",
                    text="Count"
                )
                fig_loc.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#F3F4F6",
                    yaxis=dict(autorange="reversed"),
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=360
                )
                st.plotly_chart(fig_loc, use_container_width=True)
            else:
                st.info("No location data available in current selection.")

        # Location vs Average Rating Breakdown (if multiple locations exist)
        if "location" in df.columns and df["location"].dropna().nunique() > 1:
            st.markdown("#### 🗺️ Average Rating by Location")
            loc_rating_df = df.groupby("location").agg(
                avg_rating=("rating", "mean"),
                review_count=("id", "count")
            ).reset_index().sort_values(by="review_count", ascending=False).head(10)
            
            loc_rating_df["avg_rating"] = loc_rating_df["avg_rating"].round(2)
            
            fig_loc_rating = px.bar(
                loc_rating_df,
                x="location",
                y="avg_rating",
                color="avg_rating",
                color_continuous_scale="Tealgrn",
                text="avg_rating",
                labels={"location": "City / Location", "avg_rating": "Average Rating (★)"}
            )
            fig_loc_rating.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F3F4F6",
                yaxis=dict(range=[0, 5.5]),
                margin=dict(t=10, b=10, l=10, r=10),
                height=300
            )
            st.plotly_chart(fig_loc_rating, use_container_width=True)

        st.markdown("#### 🔤 Most Frequent Discussion Keywords")
        all_words = []
        for text in df["review_text"].dropna():
            words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
            all_words.extend([w for w in words if w not in STOPWORDS])
        
        top_words = Counter(all_words).most_common(12)
        if top_words:
            kw_df = pd.DataFrame(top_words, columns=["Keyword", "Frequency"])
            fig_kw = px.bar(
                kw_df,
                x="Keyword",
                y="Frequency",
                color="Frequency",
                color_continuous_scale="Plasma"
            )
            fig_kw.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F3F4F6",
                margin=dict(t=10, b=10, l=10, r=10),
                height=280
            )
            st.plotly_chart(fig_kw, use_container_width=True)

    with tab_trends:
        st.markdown("#### 🤖 AI Model Confidence Score Distribution")
        fig_conf = px.histogram(
            df,
            x="confidence",
            nbins=20,
            color="sentiment",
            color_discrete_map={"positive": "#10B981", "negative": "#EF4444", "neutral": "#9CA3AF"},
            labels={"confidence": "LLM Confidence (0.0 to 1.0)"}
        )
        fig_conf.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#F3F4F6",
            margin=dict(t=10, b=10, l=10, r=10),
            height=320
        )
        st.plotly_chart(fig_conf, use_container_width=True)

        if "date" in df.columns and not df["date"].dropna().empty:
            st.markdown("#### 📅 Reviews by Date")
            date_counts = df["date"].dropna().value_counts().reset_index()
            date_counts.columns = ["Review Date", "Count"]
            date_counts = date_counts.head(15)

            fig_date = px.bar(
                date_counts,
                x="Review Date",
                y="Count",
                color="Count",
                color_continuous_scale="Teal"
            )
            fig_date.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#F3F4F6",
                margin=dict(t=10, b=10, l=10, r=10),
                height=300
            )
            st.plotly_chart(fig_date, use_container_width=True)

    with tab_feed:
        st.markdown("### 💬 Review Intelligence Feed")

        f_col1, f_col2, f_col3 = st.columns([2, 1, 1])
        with f_col1:
            search_query = st.text_input("🔎 Search reviews, keywords, roles, or locations...", placeholder="e.g. Developer, Bengaluru, Trainer, Management, Salary")
        with f_col2:
            sentiment_filter = st.multiselect("Sentiment", options=["positive", "negative", "neutral"], default=["positive", "negative", "neutral"])
        with f_col3:
            sort_by = st.selectbox("Sort By", options=["Rating (High to Low)", "Rating (Low to High)", "Confidence Score"])

        filtered_df = df.copy()
        if sentiment_filter:
            filtered_df = filtered_df[filtered_df["sentiment"].isin(sentiment_filter)]
        if search_query:
            q = search_query.lower()
            loc_series = filtered_df["location"].fillna("").str.lower() if "location" in filtered_df.columns else pd.Series("", index=filtered_df.index)
            filtered_df = filtered_df[
                filtered_df["review_text"].fillna("").str.lower().str.contains(q) |
                filtered_df["role"].fillna("").str.lower().str.contains(q) |
                loc_series.str.contains(q)
            ]

        if sort_by == "Rating (High to Low)":
            filtered_df = filtered_df.sort_values(by="rating", ascending=False)
        elif sort_by == "Rating (Low to High)":
            filtered_df = filtered_df.sort_values(by="rating", ascending=True)
        elif sort_by == "Confidence Score":
            filtered_df = filtered_df.sort_values(by="confidence", ascending=False)

        st.markdown(f"*Showing **{len(filtered_df)}** of **{len(df)}** total records*")

        for _, row in filtered_df.iterrows():
            sentiment_class = f"badge-{row['sentiment']}" if row['sentiment'] in ['positive', 'negative', 'neutral'] else "badge-neutral"
            rating_badge = f"{row['rating']:.1f} ★" if pd.notna(row['rating']) else "No Rating"

            # ── HTML-escape ALL user-generated text to prevent card breaking ──
            date_str  = html_mod.escape(str(row['date'])) if pd.notna(row['date']) and row['date'] else "Date unavailable"
            role_str  = html_mod.escape(str(row['role'])) if pd.notna(row['role']) and row['role'] else "Employee"
            loc_raw   = str(row['location']) if 'location' in row and pd.notna(row['location']) and row['location'] else ""
            loc_str   = html_mod.escape(loc_raw)
            loc_badge = f'<span class="badge badge-neutral" style="margin-left:0.4rem;font-size:0.72rem;">📍 {loc_str}</span>' if loc_str else ""
            # Escape review text and replace newlines with <br> for readability
            raw_msg   = str(row['review_text']) if pd.notna(row['review_text']) and row['review_text'] else ""
            review_msg = html_mod.escape(raw_msg).replace("\n", "<br>") if raw_msg else "<em style='color:#64748B'>No review text available.</em>"
            conf_val  = f"{(row['confidence'] * 100):.0f}%" if pd.notna(row['confidence']) else "N/A"
            sentiment_label = html_mod.escape(str(row['sentiment']))

            card_html = (
                f'<div class="review-box">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;flex-wrap:wrap;gap:8px;">'
                f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:6px;">'
                f'<strong style="font-size:1.05rem;color:#FFFFFF;">{role_str}</strong>'
                f'{loc_badge}'
                f'<span style="color:#94A3B8;font-size:0.85rem;">• {date_str}</span>'
                f'</div>'
                f'<div style="display:flex;gap:6px;align-items:center;">'
                f'<span class="badge badge-rating">{rating_badge}</span>'
                f'<span class="badge {sentiment_class}">{sentiment_label} ({conf_val})</span>'
                f'</div>'
                f'</div>'
                f'<div style="color:#E2E8F0;line-height:1.7;font-size:0.95rem;">'
                f'{review_msg}'
                f'</div>'
                f'</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)

        st.markdown("---")
        csv_data = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Filtered Data to CSV",
            data=csv_data,
            file_name=f"repuscope_analytics_{selected_company_filter.lower().replace(' ', '_')}.csv",
            mime="text/csv"
        )
