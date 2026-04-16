import streamlit as st

st.set_page_config(page_title="Home", page_icon="🏠", layout="wide")

st.markdown("""
    <style>
    .main {
        padding-top: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }

    html, body, [class*="css"]  {
        font-size: 18px;
    }

    h1 {
        font-size: 44px !important;
        font-weight: 800 !important;
    }

    h2 {
        font-size: 30px !important;
        font-weight: 700 !important;
    }

    h3 {
        font-size: 24px !important;
        font-weight: 700 !important;
    }

    p, label, div, span {
        font-size: 18px !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 32px !important;
    }

    [data-testid="stMetricLabel"] {
        font-size: 18px !important;
    }

    section[data-testid="stSidebar"] * {
        font-size: 18px !important;
    }

    .hero-box {
        background: linear-gradient(135deg, #eef4ff 0%, #f8fbff 100%);
        border: 1px solid #dbe7ff;
        border-radius: 22px;
        padding: 32px;
        margin-bottom: 24px;
    }

    .hero-title {
        font-size: 48px;
        font-weight: 800;
        color: #1f2a44;
        margin-bottom: 12px;
    }

    .hero-subtitle {
        font-size: 20px;
        color: #4b5563;
        line-height: 1.6;
        margin-bottom: 18px;
    }

    .section-title {
        font-size: 28px;
        font-weight: 700;
        color: #1f2a44;
        margin-top: 8px;
        margin-bottom: 14px;
    }

    .feature-card {
        background: #ffffff;
        border: 1px solid #ececec;
        border-radius: 18px;
        padding: 22px;
        min-height: 190px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
        margin-bottom: 12px;
    }

    .feature-title {
        font-size: 22px;
        font-weight: 700;
        color: #1f2a44;
        margin-bottom: 10px;
    }

    .feature-text {
        font-size: 17px;
        color: #4b5563;
        line-height: 1.6;
    }

    .highlight-box {
        background: #ffffff;
        border: 1px solid #ececec;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
        margin-bottom: 14px;
    }

    .highlight-title {
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 8px;
        color: #1f2a44;
    }

    .highlight-text {
        font-size: 17px;
        color: #4b5563;
        line-height: 1.6;
    }

    .footer-note {
        font-size: 16px;
        color: #6b7280;
        margin-top: 8px;
    }
    </style>
""", unsafe_allow_html=True)

# -----------------------------
# HERO SECTION
# -----------------------------
st.markdown("""
<div class="hero-box">
    <div class="hero-title">🏙️ UrbanStay Analytics Platform</div>
    <div class="hero-subtitle">
        Explore Melbourne property trends through interactive dashboards, market insights,
        listing analytics, and comparison-based visual storytelling.
    </div>
</div>
""", unsafe_allow_html=True)

# -----------------------------
# QUICK INTRO
# -----------------------------
st.markdown('<div class="section-title">What UrbanStay offers</div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-title">📊 Market Intelligence</div>
        <div class="feature-text">
            Analyse pricing patterns, room type behaviour, availability trends, and neighbourhood-level insights
            through interactive visualisations.
        </div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-title">🏠 Property Exploration</div>
        <div class="feature-text">
            Browse listings, apply filters, compare options, and save favourites while exploring the property dataset
            from a user-friendly interface.
        </div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-title">🛠️ Listing Management</div>
        <div class="feature-text">
            Support basic admin workflows such as adding, editing, deleting, and overriding listings to keep the system
            dynamic and realistic.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# PLATFORM HIGHLIGHTS
# -----------------------------
st.markdown('<div class="section-title">Platform highlights</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="highlight-box">
        <div class="highlight-title">🔎 Interactive filtering</div>
        <div class="highlight-text">
            Users can filter data by neighbourhood, room type, price, source, and availability to explore the market from multiple perspectives.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="highlight-box">
        <div class="highlight-title">📈 Analytics-first experience</div>
        <div class="highlight-text">
            The core focus of UrbanStay is analytics, helping users understand market patterns rather than simply viewing listings.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="highlight-box">
        <div class="highlight-title">⚖️ Comparison insights</div>
        <div class="highlight-text">
            Compare neighbourhoods and room types side by side to identify premium areas, pricing differences, and listing behaviour.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="highlight-box">
        <div class="highlight-title">💡 Business-focused storytelling</div>
        <div class="highlight-text">
            Dynamic insights and visual explanations help transform raw data into meaningful observations for decision-making.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# NAVIGATION SECTION
# -----------------------------
st.markdown('<div class="section-title">Explore the platform</div>', unsafe_allow_html=True)

nav1, nav2, nav3 = st.columns(3)

with nav1:
    st.info(
        "**Overview**\n\n"
        "Get a quick summary of the platform, key metrics, and overall market snapshot."
    )

with nav2:
    st.success(
        "**Market Insights**\n\n"
        "Dive into analytics dashboards, dynamic insights, and comparison-based visual analysis."
    )

with nav3:
    st.warning(
        "**Property Explorer**\n\n"
        "Browse property listings, use filters, and interact with saved favourites."
    )

st.markdown("""
<div class="footer-note">
Use the sidebar to move between sections of the UrbanStay platform.
</div>
""", unsafe_allow_html=True)