"""
RepuScope - Premium Dark UI Styles
Deep navy background compatible with the logo navy-blue palette.
Professional Inter + Manrope typography - all text fully visible.
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

html, body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    -webkit-font-smoothing: antialiased !important;
}

/* Typography for text elements (excluding icons) */
p, label, input, textarea, li, a, td, th {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

span:not([class*="material"]):not([data-testid*="icon"]),
div:not([data-testid*="icon"]) {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Fix Streamlit Icon Ligatures (keyboard_double_arrow_right, etc.) */
[data-testid="stIconMaterial"],
[data-testid="stIconMaterial"] *,
[class*="material-symbols"],
[class*="material-symbols"] *,
[class*="material-icons"],
[class*="material-icons"] *,
button[data-testid="stSidebarCollapseButton"],
button[data-testid="stSidebarCollapseButton"] *,
[data-testid="collapsedControl"],
[data-testid="collapsedControl"] * {
    font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons', sans-serif !important;
    font-style: normal !important;
    text-transform: none !important;
    letter-spacing: normal !important;
    white-space: nowrap !important;
}

.stApp {
    background: linear-gradient(145deg, #071020 0%, #0A1628 60%, #0D1F35 100%) !important;
    color: #E4EAF6 !important;
}

header[data-testid="stHeader"] {
    background: rgba(7, 16, 32, 0.97) !important;
    backdrop-filter: blur(16px) !important;
    border-bottom: 1px solid rgba(59, 130, 246, 0.14) !important;
}

.main .block-container { padding-top: 1.2rem !important; }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #060F1E 0%, #0A1628 100%) !important;
    border-right: 1px solid rgba(59, 130, 246, 0.16) !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span:not([class*="material"]),
section[data-testid="stSidebar"] div, section[data-testid="stSidebar"] li {
    color: #B8CCE0 !important; font-size: 0.88rem !important;
}

section[data-testid="stSidebar"] label {
    color: #7EB8F7 !important; font-weight: 600 !important;
    font-size: 0.84rem !important; letter-spacing: 0.02em !important;
}

section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] h4 {
    color: #FFFFFF !important; font-family: 'Manrope', sans-serif !important; font-weight: 800 !important;
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Manrope', 'Inter', sans-serif !important;
    color: #FFFFFF !important; font-weight: 800 !important; letter-spacing: -0.02em !important;
}

.stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
.stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
    color: #E8F0FF !important; font-family: 'Manrope', sans-serif !important;
    font-weight: 700 !important; margin-top: 0.8rem !important; margin-bottom: 0.4rem !important;
}

.stMarkdown p, .stMarkdown li, [data-testid="stMarkdownContainer"] p {
    color: #C0CDE3 !important; font-size: 0.94rem !important; line-height: 1.7 !important;
}

[data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1px solid rgba(59, 130, 246, 0.14) !important; gap: 2px !important;
}

button[data-baseweb="tab"] {
    background: transparent !important; color: #6A90B5 !important;
    font-family: 'Inter', sans-serif !important; font-size: 0.90rem !important;
    font-weight: 600 !important; padding: 0.5rem 0.95rem !important;
    border-radius: 8px 8px 0 0 !important; border: none !important;
    border-bottom: 2px solid transparent !important; transition: all 0.2s ease !important;
}

button[data-baseweb="tab"]:hover {
    color: #D0E4F8 !important; background: rgba(59, 130, 246, 0.07) !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #60A5FA !important; border-bottom: 2px solid #3B82F6 !important;
    font-weight: 700 !important; background: rgba(59, 130, 246, 0.09) !important;
}

button[data-baseweb="tab"] p, button[data-baseweb="tab"] span, button[data-baseweb="tab"] div {
    color: inherit !important; font-weight: inherit !important; font-family: 'Inter', sans-serif !important;
}

input, textarea {
    background: #0C1A2C !important; color: #E4EAF6 !important;
    border: 1px solid rgba(59, 130, 246, 0.22) !important;
    border-radius: 8px !important; font-family: 'Inter', sans-serif !important; font-size: 0.91rem !important;
}

input::placeholder { color: #3D5872 !important; }

[data-baseweb="select"] {
    background: #0C1A2C !important; border: 1px solid rgba(59, 130, 246, 0.22) !important; border-radius: 8px !important;
}

[data-baseweb="select"] * { color: #E4EAF6 !important; font-family: 'Inter', sans-serif !important; background: #0C1A2C !important; }

[data-baseweb="menu"] { background: #0C1A2C !important; border: 1px solid rgba(59, 130, 246, 0.18) !important; }

[data-baseweb="option"] { color: #C0CDE3 !important; background: transparent !important; }
[data-baseweb="option"]:hover { background: rgba(59, 130, 246, 0.1) !important; color: #FFFFFF !important; }

[data-baseweb="tag"] {
    background: rgba(59, 130, 246, 0.18) !important;
    border: 1px solid rgba(59, 130, 246, 0.38) !important; border-radius: 6px !important;
}
[data-baseweb="tag"] span { color: #93C5FD !important; font-weight: 600 !important; }

.brand-title {
    font-family: 'Manrope', 'Inter', sans-serif !important;
    font-size: 3.2rem;
    font-weight: 900;
    letter-spacing: -0.035em;
    line-height: 1.05;
    margin: 0;
    display: inline-flex;
    align-items: baseline;
}

.brand-title-repu {
    color: #FFFFFF !important;
}

.brand-title-scope {
    color: #1D72FE !important;
    background: linear-gradient(135deg, #2563EB 0%, #1D72FE 50%, #38BDF8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.brand-tagline {
    font-family: 'Inter', sans-serif !important;
    color: #94B4D4 !important;
    font-size: 1.05rem;
    font-weight: 400;
    letter-spacing: 0.01em;
    margin-top: 0.35rem;
    margin-bottom: 0;
}

.metric-card {
    background: linear-gradient(145deg, rgba(11,24,44,0.95), rgba(8,18,34,0.85));
    border: 1px solid rgba(59, 130, 246, 0.16); backdrop-filter: blur(10px);
    border-radius: 14px; padding: 1.15rem 0.9rem; text-align: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.45); transition: all 0.25s ease;
}

.metric-card:hover {
    transform: translateY(-3px); border-color: rgba(59, 130, 246, 0.42);
    box-shadow: 0 10px 30px rgba(59, 130, 246, 0.16);
}

.metric-value {
    font-family: 'Manrope', sans-serif !important; font-size: 2rem; font-weight: 900;
    margin: 0.2rem 0; color: #FFFFFF !important; letter-spacing: -0.03em;
}

.metric-label {
    font-family: 'Inter', sans-serif !important; font-size: 0.70rem;
    text-transform: uppercase; letter-spacing: 0.1em; color: #445E78 !important; font-weight: 700;
}

.review-box {
    background: linear-gradient(145deg, rgba(11,24,44,0.9), rgba(8,18,34,0.8));
    border: 1px solid rgba(59, 130, 246, 0.1); backdrop-filter: blur(8px);
    border-radius: 12px; padding: 1.2rem 1.4rem; margin-bottom: 0.9rem; transition: all 0.2s ease;
}

.review-box:hover {
    border-color: rgba(59, 130, 246, 0.32); box-shadow: 0 6px 22px rgba(59, 130, 246, 0.1);
}

.badge {
    display: inline-flex; align-items: center; padding: 0.20rem 0.65rem;
    border-radius: 9999px; font-family: 'Inter', sans-serif !important;
    font-size: 0.71rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.07em; white-space: nowrap;
}

.badge-positive { background: rgba(16,185,129,0.12); color: #34D399 !important; border: 1px solid rgba(16,185,129,0.35); }
.badge-negative { background: rgba(239,68,68,0.12); color: #F87171 !important; border: 1px solid rgba(239,68,68,0.35); }
.badge-neutral  { background: rgba(96,120,160,0.12); color: #90AECB !important; border: 1px solid rgba(96,120,160,0.32); }
.badge-rating   { background: rgba(245,158,11,0.12); color: #FCD34D !important; border: 1px solid rgba(245,158,11,0.35); }

.stButton > button {
    background: linear-gradient(135deg, #1D4ED8 0%, #2563EB 100%) !important;
    color: #FFFFFF !important; font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important; font-size: 0.87rem !important; border-radius: 10px !important;
    border: 1px solid rgba(59, 130, 246, 0.35) !important; padding: 0.58rem 1.1rem !important;
    box-shadow: 0 4px 14px rgba(29,78,216,0.38) !important; transition: all 0.22s ease !important;
    letter-spacing: 0.02em !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    background: linear-gradient(135deg, #2563EB 0%, #3B82F6 100%) !important;
    box-shadow: 0 8px 22px rgba(59, 130, 246, 0.42) !important;
}

[data-testid="stCheckbox"] label p { color: #8AACC8 !important; font-size: 0.87rem !important; }

[data-testid="stAlert"] {
    background: rgba(59,130,246,0.07) !important; border: 1px solid rgba(59,130,246,0.22) !important;
    border-radius: 10px !important; color: #B8CCE0 !important;
}

hr { border-color: rgba(59, 130, 246, 0.1) !important; margin: 0.8rem 0 !important; }

::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: rgba(0,0,0,0.12); }
::-webkit-scrollbar-thumb { background: rgba(59,130,246,0.28); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(59,130,246,0.48); }
</style>
"""
