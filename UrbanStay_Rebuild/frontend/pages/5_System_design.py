import streamlit as st

st.set_page_config(page_title="System Design", layout="wide")

st.markdown("""
    <style>
        .block-container {
            max-width: 1450px;
            padding-left: 2rem;
            padding-right: 2rem;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        html, body, [class*="css"] {
            font-size: 18px;
        }

        h1 {
            font-size: 40px !important;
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

        .hero-box {
            background: linear-gradient(135deg, #eef4ff 0%, #f8fbff 100%);
            border: 1px solid #dbe7ff;
            border-radius: 22px;
            padding: 28px;
            margin-bottom: 24px;
        }

        .hero-title {
            font-size: 42px;
            font-weight: 800;
            color: #1f2a44;
            margin-bottom: 10px;
        }

        .hero-subtitle {
            font-size: 19px;
            color: #4b5563;
            line-height: 1.6;
        }

        .section-title {
            font-size: 28px;
            font-weight: 700;
            color: #1f2a44;
            margin-top: 6px;
            margin-bottom: 14px;
        }

        .card {
            background: #ffffff;
            border: 1px solid #ececec;
            border-radius: 18px;
            padding: 22px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
            margin-bottom: 14px;
            min-height: 180px;
        }

        .card-title {
            font-size: 21px;
            font-weight: 700;
            margin-bottom: 10px;
            color: #1f2a44;
        }

        .card-text {
            font-size: 17px;
            color: #4b5563;
            line-height: 1.65;
        }

        .flow-box {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 18px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
            min-height: 150px;
            margin-bottom: 12px;
        }

        .flow-title {
            font-size: 22px;
            font-weight: 700;
            color: #1f2a44;
            margin-bottom: 8px;
        }

        .flow-text {
            font-size: 16px;
            color: #4b5563;
            line-height: 1.6;
        }

        .arrow {
            text-align: center;
            font-size: 34px;
            color: #6b7280;
            margin-top: 40px;
        }

        .mini-box {
            background: #ffffff;
            border: 1px solid #ececec;
            border-radius: 16px;
            padding: 18px;
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.04);
            margin-bottom: 12px;
        }

        .mini-title {
            font-size: 19px;
            font-weight: 700;
            color: #1f2a44;
            margin-bottom: 8px;
        }

        .mini-text {
            font-size: 16px;
            color: #4b5563;
            line-height: 1.6;
        }
    </style>
""", unsafe_allow_html=True)

# -----------------------------
# HERO
# -----------------------------
st.markdown("""
<div class="hero-box">
    <div class="hero-title">🧠 System Design & Analytics Architecture</div>
    <div class="hero-subtitle">
        This page explains how UrbanStay works as an analytics-focused platform,
        showing how data is collected, processed, analysed, and transformed into
        interactive insights for users.
    </div>
</div>
""", unsafe_allow_html=True)

# -----------------------------
# PURPOSE
# -----------------------------
st.markdown('<div class="section-title">🎯 Purpose of the system</div>', unsafe_allow_html=True)

st.markdown("""
<div class="card">
    <div class="card-title">Why UrbanStay was designed</div>
    <div class="card-text">
        UrbanStay is designed as an analytics-first platform rather than a simple listing website.
        Its purpose is to help users understand property pricing behaviour, room type patterns,
        availability trends, and market differences across Melbourne. The platform supports both
        descriptive analytics and interactive exploration by combining database records, backend
        processing, dynamic filtering, and visual storytelling.
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# ARCHITECTURE FLOW
# -----------------------------
st.markdown('<div class="section-title">🏗️ High-Level System Architecture</div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns([1.2, 0.2, 1.2, 0.2])

with c1:
    st.markdown("""
    <div class="flow-box">
        <div class="flow-title">🗄️ Data Layer</div>
        <div class="flow-text">
            MySQL stores core listing data, owner-added listings, overrides, and favorites.
            This layer acts as the central source of structured data for the platform.
        </div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown('<div class="arrow">→</div>', unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="flow-box">
        <div class="flow-title">⚙️ Backend Layer</div>
        <div class="flow-text">
            Flask API routes retrieve, merge, update, and expose listing data.
            This layer handles business logic such as combining dataset and admin listings.
        </div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown('<div class="arrow">→</div>', unsafe_allow_html=True)

c5, c6, c7, c8 = st.columns([1.2, 0.2, 1.2, 0.2])

with c5:
    st.markdown("""
    <div class="flow-box">
        <div class="flow-title">📊 Analytics Layer</div>
        <div class="flow-text">
            Filtering, grouping, aggregation, comparison logic, and dynamic interpretation
            are applied to turn raw listing data into useful analytical outputs.
        </div>
    </div>
    """, unsafe_allow_html=True)

with c6:
    st.markdown('<div class="arrow">→</div>', unsafe_allow_html=True)

with c7:
    st.markdown("""
    <div class="flow-box">
        <div class="flow-title">🖥️ Frontend Layer</div>
        <div class="flow-text">
            Streamlit presents KPIs, charts, comparisons, recommendations, and exploratory views
            in an interactive and user-friendly dashboard environment.
        </div>
    </div>
    """, unsafe_allow_html=True)

with c8:
    st.markdown('<div class="arrow">→</div>', unsafe_allow_html=True)

c9, _, _, _ = st.columns([1.2, 0.2, 1.2, 0.2])

with c9:
    st.markdown("""
    <div class="flow-box">
        <div class="flow-title">💡 User Decision Support</div>
        <div class="flow-text">
            Users receive actionable market insights, comparisons, and platform-supported
            interpretation rather than just raw property records.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# LAYERS EXPLAINED
# -----------------------------
st.markdown('<div class="section-title">🧩 Core system layers</div>', unsafe_allow_html=True)

l1, l2 = st.columns(2)

with l1:
    st.markdown("""
    <div class="card">
        <div class="card-title">1. Data Management Layer</div>
        <div class="card-text">
            The database stores multiple categories of information:
            <ul>
                <li>Original dataset listings</li>
                <li>Owner/admin-added listings</li>
                <li>Override records that replace dataset entries</li>
                <li>Favorites saved by users</li>
            </ul>
            This structure allows the platform to remain dynamic while keeping a strong analytical base.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <div class="card-title">2. API & Processing Layer</div>
        <div class="card-text">
            Flask acts as the communication bridge between the database and the dashboard.
            API routes provide property records, update listing changes, manage overrides,
            and support favorites. Backend logic also merges multiple data sources into a single
            analytics-ready dataset for the frontend.
        </div>
    </div>
    """, unsafe_allow_html=True)

with l2:
    st.markdown("""
    <div class="card">
        <div class="card-title">3. Analytics Layer</div>
        <div class="card-text">
            This layer performs the analytical work of the platform. It applies:
            <ul>
                <li>price aggregation by neighbourhood and room type</li>
                <li>availability-based comparisons</li>
                <li>distribution analysis</li>
                <li>filtered views based on user selection</li>
                <li>dynamic insight generation and comparison logic</li>
            </ul>
            This is the most important layer because it transforms stored records into decision-support information.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <div class="card-title">4. Presentation Layer</div>
        <div class="card-text">
            The Streamlit interface delivers the analytical outputs through dashboards,
            metric cards, tables, filters, comparisons, and explanatory sections.
            The aim is to make the insights accessible, interactive, and easy to interpret.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# ANALYTICS FOCUS
# -----------------------------
st.markdown('<div class="section-title">📈 Why this is an analytics platform</div>', unsafe_allow_html=True)

a1, a2, a3 = st.columns(3)

with a1:
    st.markdown("""
    <div class="mini-box">
        <div class="mini-title">Dynamic filtering</div>
        <div class="mini-text">
            Users can filter by neighbourhood, room type, price, source, and availability,
            allowing the system to generate context-specific analytical views.
        </div>
    </div>
    """, unsafe_allow_html=True)

with a2:
    st.markdown("""
    <div class="mini-box">
        <div class="mini-title">Comparative analysis</div>
        <div class="mini-text">
            The platform supports direct comparison of neighbourhoods and room types,
            helping users evaluate differences in value, supply, and listing behaviour.
        </div>
    </div>
    """, unsafe_allow_html=True)

with a3:
    st.markdown("""
    <div class="mini-box">
        <div class="mini-title">Interpretive outputs</div>
        <div class="mini-text">
            Insights, recommendations, and limitations are included so the platform
            does more than display data — it helps interpret the market.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# FUNCTIONAL / NON-FUNCTIONAL
# -----------------------------
st.markdown('<div class="section-title">📝 Functional and non-functional design view</div>', unsafe_allow_html=True)

f1, f2 = st.columns(2)

with f1:
    st.markdown("""
    <div class="card">
        <div class="card-title">Functional capabilities</div>
        <div class="card-text">
            <ul>
                <li>Display property analytics and KPIs</li>
                <li>Filter and explore listing data</li>
                <li>Compare market segments</li>
                <li>Generate dynamic recommendations</li>
                <li>Save favorite properties</li>
                <li>Add, edit, delete, and override listings through admin tools</li>
            </ul>
        </div>
    </div>
    """, unsafe_allow_html=True)

with f2:
    st.markdown("""
    <div class="card">
        <div class="card-title">Non-functional considerations</div>
        <div class="card-text">
            <ul>
                <li><b>Usability:</b> simple navigation and clear dashboards</li>
                <li><b>Performance:</b> live API calls and pre-structured views</li>
                <li><b>Maintainability:</b> separation of frontend, backend, and database logic</li>
                <li><b>Scalability:</b> modular routes and page-based dashboard design</li>
                <li><b>Reliability:</b> integrated CRUD logic and consistent data handling</li>
            </ul>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# ETHICS / LIMITATIONS
# -----------------------------
st.markdown('<div class="section-title">⚖️ Ethical, quality, and limitation considerations</div>', unsafe_allow_html=True)

e1, e2 = st.columns(2)

with e1:
    st.markdown("""
    <div class="card">
        <div class="card-title">Ethical and data considerations</div>
        <div class="card-text">
            The platform combines original dataset information with user-managed and override records.
            This improves flexibility, but it also means that analytical outputs depend on the quality,
            consistency, and completeness of stored data. Users should understand that the system
            supports evidence-based interpretation, not guaranteed predictions.
        </div>
    </div>
    """, unsafe_allow_html=True)

with e2:
    st.markdown("""
    <div class="card">
        <div class="card-title">System limitations</div>
        <div class="card-text">
            UrbanStay currently performs descriptive and comparative analytics rather than predictive analytics.
            It does not yet include machine learning, demand forecasting, or real-time external market feeds.
            Therefore, the system is strong for market understanding, but still has room for deeper future intelligence.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# FUTURE IMPROVEMENTS
# -----------------------------
st.markdown('<div class="section-title">🔄 Future enhancement opportunities</div>', unsafe_allow_html=True)

u1, u2, u3 = st.columns(3)

with u1:
    st.markdown("""
    <div class="mini-box">
        <div class="mini-title">Predictive analytics</div>
        <div class="mini-text">
            Add price forecasting or demand prediction models to move from descriptive analytics
            toward predictive decision support.
        </div>
    </div>
    """, unsafe_allow_html=True)

with u2:
    st.markdown("""
    <div class="mini-box">
        <div class="mini-title">Real-time data integration</div>
        <div class="mini-text">
            Connect live property feeds or external APIs to improve freshness, reliability, and market responsiveness.
        </div>
    </div>
    """, unsafe_allow_html=True)

with u3:
    st.markdown("""
    <div class="mini-box">
        <div class="mini-title">Advanced user intelligence</div>
        <div class="mini-text">
            Add personalised recommendation logic, portfolio-style comparisons, or investor-focused strategy modules.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# CLOSING
# -----------------------------
st.markdown("""
<div class="card">
    <div class="card-title">✅ System design summary</div>
    <div class="card-text">
        UrbanStay is designed as a layered analytics platform that transforms property records into
        structured market intelligence. Its design supports interactive exploration, descriptive analytics,
        comparison-driven interpretation, and decision-support outputs. This makes the system suitable
        not only as a working prototype, but also as an analytically meaningful ICT project artefact.
    </div>
</div>
""", unsafe_allow_html=True)