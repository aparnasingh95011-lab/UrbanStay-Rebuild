import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Overview", layout="wide")

# -----------------------------
# PAGE STYLING
# -----------------------------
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

        [data-testid="stMetricValue"] {
            font-size: 30px !important;
            font-weight: 700 !important;
        }

        [data-testid="stMetricLabel"] {
            font-size: 17px !important;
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

        .summary-card {
            background: #ffffff;
            border: 1px solid #ececec;
            border-radius: 18px;
            padding: 22px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
            margin-bottom: 14px;
            min-height: 185px;
        }

        .summary-title {
            font-size: 21px;
            font-weight: 700;
            margin-bottom: 10px;
            color: #1f2a44;
        }

        .summary-text {
            font-size: 17px;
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

        .insight-box {
            background: #ffffff;
            border: 1px solid #ececec;
            border-radius: 18px;
            padding: 20px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
            margin-bottom: 14px;
        }

        .insight-title {
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 8px;
            color: #1f2a44;
        }

        .insight-text {
            font-size: 17px;
            color: #4b5563;
            line-height: 1.6;
        }

        .nav-card {
            background: #ffffff;
            border: 1px solid #ececec;
            border-radius: 18px;
            padding: 22px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
            margin-bottom: 14px;
            min-height: 165px;
        }

        .nav-title {
            font-size: 21px;
            font-weight: 700;
            margin-bottom: 10px;
            color: #1f2a44;
        }

        .nav-text {
            font-size: 17px;
            color: #4b5563;
            line-height: 1.6;
        }
    </style>
""", unsafe_allow_html=True)

# -----------------------------
# HERO SECTION
# -----------------------------
st.markdown("""
<div class="hero-box">
    <div class="hero-title">📊 Overview Dashboard</div>
    <div class="hero-subtitle">
        Get a high-level snapshot of the UrbanStay platform through key market indicators,
        platform composition, and executive-level summaries across Melbourne listings.
    </div>
</div>
""", unsafe_allow_html=True)

API_URL = "http://127.0.0.1:5000"

# -----------------------------
# LOAD DATA
# -----------------------------
try:
    response = requests.get(f"{API_URL}/all-properties")
    response.raise_for_status()
    data = response.json()
    df = pd.DataFrame(data) if data else pd.DataFrame()
except Exception as e:
    st.error(f"⚠️ Error loading overview data: {e}")
    st.stop()

if df.empty:
    st.warning("No data available.")
    st.stop()

# -----------------------------
# CLEAN DATA
# -----------------------------
expected_defaults = {
    "id": None,
    "property_name": "Untitled Property",
    "neighbourhood": "Unknown",
    "room_type": "Unknown",
    "price": 0,
    "availability_365": 0,
    "minimum_nights": 1,
    "source": "Unknown"
}

for col, default_value in expected_defaults.items():
    if col not in df.columns:
        df[col] = default_value

df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)
df["availability_365"] = pd.to_numeric(df["availability_365"], errors="coerce").fillna(0)
df["minimum_nights"] = pd.to_numeric(df["minimum_nights"], errors="coerce").fillna(1)

df["neighbourhood"] = df["neighbourhood"].fillna("Unknown").astype(str)
df["room_type"] = df["room_type"].fillna("Unknown").astype(str)
df["source"] = df["source"].fillna("Unknown").astype(str)

valid_df = df[df["price"] > 0].copy()

if valid_df.empty:
    st.warning("No valid pricing data available.")
    st.stop()

# -----------------------------
# KPI CALCULATIONS
# -----------------------------
total_listings = len(valid_df)
avg_price = valid_df["price"].mean()
highest_price = valid_df["price"].max()
avg_availability = valid_df["availability_365"].mean()
total_neighbourhoods = valid_df["neighbourhood"].nunique()
most_common_room_type = valid_df["room_type"].mode()[0] if not valid_df["room_type"].mode().empty else "Unknown"

top_neighbourhood = (
    valid_df.groupby("neighbourhood")["price"]
    .mean()
    .sort_values(ascending=False)
    .index[0]
)

top_room_type = (
    valid_df.groupby("room_type")["price"]
    .mean()
    .sort_values(ascending=False)
    .index[0]
)

dominant_source = valid_df["source"].value_counts().index[0]

price_std = valid_df["price"].std()
if pd.isna(price_std):
    price_std = 0

if price_std < 20:
    variation_comment = "Pricing across the platform is relatively stable."
elif price_std < 60:
    variation_comment = "Pricing shows moderate variation across listings."
else:
    variation_comment = "Pricing varies widely, indicating a more segmented market."

avg_minimum_nights = valid_df["minimum_nights"].mean()

# -----------------------------
# KPI SECTION
# -----------------------------
st.markdown('<div class="section-title">📌 Key Metrics</div>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
c4, c5, c6 = st.columns(3)

with c1:
    st.metric("Total Listings", f"{total_listings:,}")

with c2:
    st.metric("Average Price", f"${avg_price:,.2f}")

with c3:
    st.metric("Highest Price", f"${highest_price:,.2f}")

with c4:
    st.metric("Average Availability", f"{avg_availability:.0f} days")

with c5:
    st.metric("Neighbourhoods Covered", f"{total_neighbourhoods}")

with c6:
    st.metric("Most Common Room Type", most_common_room_type)

st.markdown("---")

# -----------------------------
# EXECUTIVE HIGHLIGHTS
# -----------------------------
st.markdown('<div class="section-title">🌟 Executive Highlights</div>', unsafe_allow_html=True)

s1, s2, s3 = st.columns(3)

with s1:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">📍 Premium Area</div>
        <div class="summary-text">
            <b>{top_neighbourhood}</b> is currently the highest-priced neighbourhood
            based on average listing price, making it the strongest premium location in the dataset.
        </div>
    </div>
    """, unsafe_allow_html=True)

with s2:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">🏠 Leading Room Category</div>
        <div class="summary-text">
            <b>{top_room_type}</b> has the highest average price, while
            <b>{most_common_room_type}</b> is the most frequently occurring room type across listings.
        </div>
    </div>
    """, unsafe_allow_html=True)

with s3:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">🧭 Platform Composition</div>
        <div class="summary-text">
            The dominant listing source is <b>{dominant_source}</b>, and the platform currently spans
            <b>{total_neighbourhoods}</b> neighbourhoods across the Melbourne market.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# RANKED TABLES
# -----------------------------
st.markdown('<div class="section-title">📋 Ranked Market Summaries</div>', unsafe_allow_html=True)

t1, t2 = st.columns(2)

with t1:
    st.markdown("### Top 5 Premium Neighbourhoods")

    top_neigh_table = (
        valid_df.groupby("neighbourhood", as_index=False)
        .agg(
            average_price=("price", "mean"),
            listing_count=("id", "count"),
            average_availability=("availability_365", "mean")
        )
        .sort_values(by="average_price", ascending=False)
        .head(5)
    )

    top_neigh_table["average_price"] = top_neigh_table["average_price"].round(2)
    top_neigh_table["average_availability"] = top_neigh_table["average_availability"].round(1)

    st.dataframe(top_neigh_table, use_container_width=True)

with t2:
    st.markdown("### Room Type Summary")

    room_type_table = (
        valid_df.groupby("room_type", as_index=False)
        .agg(
            average_price=("price", "mean"),
            listing_count=("id", "count"),
            average_minimum_nights=("minimum_nights", "mean")
        )
        .sort_values(by="average_price", ascending=False)
    )

    room_type_table["average_price"] = room_type_table["average_price"].round(2)
    room_type_table["average_minimum_nights"] = room_type_table["average_minimum_nights"].round(1)

    st.dataframe(room_type_table, use_container_width=True)

st.markdown("---")

# -----------------------------
# BUSINESS INTERPRETATION
# -----------------------------
st.markdown('<div class="section-title">💡 Business Interpretation</div>', unsafe_allow_html=True)

i1, i2 = st.columns(2)

with i1:
    st.markdown(f"""
    <div class="insight-box">
        <div class="insight-title">📊 Market Positioning</div>
        <div class="insight-text">
            The UrbanStay platform currently manages <b>{total_listings:,}</b> active listings with an average price
            of <b>${avg_price:,.2f}</b>. <b>{top_neighbourhood}</b> leads the market in price positioning,
            suggesting that location continues to play a strong role in perceived property value.
        </div>
    </div>
    """, unsafe_allow_html=True)

with i2:
    st.markdown(f"""
    <div class="insight-box">
        <div class="insight-title">🧠 Executive Insight</div>
        <div class="insight-text">
            Average availability currently sits at <b>{avg_availability:.0f} days</b>, while average minimum nights
            are <b>{avg_minimum_nights:.1f}</b>. {variation_comment} This indicates that the platform includes both
            standardised listings and more differentiated pricing segments.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# WHAT THIS PLATFORM HELPS WITH
# -----------------------------
st.markdown('<div class="section-title">🚀 What this platform helps users do</div>', unsafe_allow_html=True)

p1, p2, p3 = st.columns(3)

with p1:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-title">📈 Understand the market</div>
        <div class="nav-text">
            View pricing behaviour, identify premium areas, and understand which room categories lead the market.
        </div>
    </div>
    """, unsafe_allow_html=True)

with p2:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-title">🔍 Explore listings strategically</div>
        <div class="nav-text">
            Move beyond raw listings and use interactive exploration tools to interpret market segments more effectively.
        </div>
    </div>
    """, unsafe_allow_html=True)

with p3:
    st.markdown("""
    <div class="nav-card">
        <div class="nav-title">⚖️ Support better decisions</div>
        <div class="nav-text">
            Use visual analytics, summary metrics, and deeper insights to make more informed property-related observations.
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# -----------------------------
# NAVIGATION / NEXT STEPS
# -----------------------------
st.markdown('<div class="section-title">🧭 Continue exploring</div>', unsafe_allow_html=True)

n1, n2 = st.columns(2)

with n1:
    st.info(
        "**Market Insights**\n\n"
        "Go deeper into pricing behaviour, comparison analysis, room type trends, and interactive market analytics."
    )

with n2:
    st.success(
        "**Property Explorer**\n\n"
        "Browse listings, apply filters, view property-level details, and interact with saved favourites."
    )