"""
RepuScope - Premium Dark UI Styles & Custom CSS
Seamless dark mode, crisp typography, glowing accent cards, and readable sidebar text.
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* Global Font & Theme Base (exclude icon fonts so Material Icons render as actual arrows) */
html, body, p, span:not([class*="material"]):not([data-testid*="icon"]), div:not([data-testid*="icon"]), label, button, input {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Ensure Material Symbols and Streamlit icons stay intact */
[data-testid="stIconMaterial"], 
[class*="material-symbols"], 
[class*="material-icons"],
button[data-testid="stSidebarCollapseButton"] span,
button[data-testid="stSidebarCollapseButton"] i,
[data-testid="collapsedControl"] span {
    font-family: 'Material Symbols Rounded', 'Material Icons', sans-serif !important;
}

/* Make Streamlit Header seamless dark (fixes the white upper bar) */
header[data-testid="stHeader"] {
    background: rgba(10, 13, 20, 0.95) !important;
    backdrop-filter: blur(12px) !important;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
}

/* App Background */
.stApp {
    background: radial-gradient(circle at 15% 15%, #131826 0%, #090C14 100%) !important;
    color: #F3F4F6 !important;
}

/* Sidebar Styling & High-Contrast Typography */
section[data-testid="stSidebar"] {
    background-color: #0F1420 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
}

section[data-testid="stSidebar"] p, 
section[data-testid="stSidebar"] span:not([class*="material"]),
section[data-testid="stSidebar"] div {
    color: #E5E7EB;
}

section[data-testid="stSidebar"] label {
    color: #93C5FD !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
}

section[data-testid="stSidebar"] h1, 
section[data-testid="stSidebar"] h2, 
section[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

/* Input Fields */
input, textarea, [data-baseweb="select"] {
    background-color: #171E2E !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 8px !important;
}

[data-baseweb="select"] * {
    color: #FFFFFF !important;
}

/* Typography & Titles */
.brand-title {
    background: linear-gradient(135deg, #60A5FA 0%, #A78BFA 45%, #F472B6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 3.2rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.1;
    margin-bottom: 0.35rem;
}

.brand-tagline {
    color: #94A3B8;
    font-size: 1.18rem;
    font-weight: 400;
    letter-spacing: -0.01em;
    margin-bottom: 2rem;
}

/* Glassmorphism Metric Cards */
.metric-card {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(14px);
    border-radius: 16px;
    padding: 1.25rem 1rem;
    text-align: center;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    transition: all 0.25s ease;
}

.metric-card:hover {
    transform: translateY(-3px);
    border-color: rgba(96, 165, 250, 0.4);
    box-shadow: 0 14px 40px rgba(96, 165, 250, 0.15);
}

.metric-value {
    font-size: 2.2rem;
    font-weight: 800;
    margin: 0.25rem 0;
    color: #FFFFFF;
}

.metric-label {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #94A3B8;
    font-weight: 700;
}

/* Review Card Container */
.review-box {
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(10px);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.1rem;
    transition: all 0.2s ease;
}

.review-box:hover {
    border-color: rgba(167, 139, 250, 0.4);
    background: rgba(255, 255, 255, 0.04);
}

/* Status Badges */
.badge {
    display: inline-flex;
    align-items: center;
    padding: 0.25rem 0.75rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.badge-positive {
    background: rgba(16, 185, 129, 0.15);
    color: #34D399 !important;
    border: 1px solid rgba(16, 185, 129, 0.4);
}

.badge-negative {
    background: rgba(239, 68, 68, 0.15);
    color: #F87171 !important;
    border: 1px solid rgba(239, 68, 68, 0.4);
}

.badge-neutral {
    background: rgba(148, 163, 184, 0.15);
    color: #CBD5E1 !important;
    border: 1px solid rgba(148, 163, 184, 0.4);
}

.badge-rating {
    background: rgba(245, 158, 11, 0.15);
    color: #FBBF24 !important;
    border: 1px solid rgba(245, 158, 11, 0.4);
}

/* Primary Action Buttons */
.stButton > button {
    background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border-radius: 10px !important;
    border: none !important;
    padding: 0.65rem 1.3rem !important;
    box-shadow: 0 4px 18px rgba(59, 130, 246, 0.35) !important;
    transition: all 0.25s ease !important;
    letter-spacing: 0.02em !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.5) !important;
}

/* Custom Scrollbars */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}
::-webkit-scrollbar-track {
    background: rgba(0, 0, 0, 0.2);
}
::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.15);
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
    background: rgba(255, 255, 255, 0.3);
}
</style>
"""
