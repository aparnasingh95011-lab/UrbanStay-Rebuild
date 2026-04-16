import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Market Insights", layout="wide")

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
            font-weight: 700 !important;
        }

        h2 {
            font-size: 30px !important;
            font-weight: 600 !important;
        }

        h3 {
            font-size: 24px !important;
            font-weight: 600 !important;
        }

        [data-testid="stMetricValue"] {
            font-size: 30px !important;
            font-weight: 700 !important;
        }

        [data-testid="stMetricLabel"] {
            font-size: 17px !important;
        }
    </style>
""", unsafe_allow_html=True)

st.title("📊 Market Insights")
st.write("Explore pricing trends, room type patterns, availability behaviour, and segment comparisons across UrbanStay properties.")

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
    st.error(f"⚠️ Error loading data from backend: {e}")
    st.stop()

if df.empty:
    st.warning("No property data available.")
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
df["property_name"] = df["property_name"].fillna("Untitled Property").astype(str)
df["source"] = df["source"].fillna("Unknown").astype(str)

df = df[df["price"] > 0].copy()

if df.empty:
    st.warning("No valid property data available for analytics.")
    st.stop()

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("🔎 Filter Insights")

neighbourhood_options = ["All"] + sorted(df["neighbourhood"].dropna().unique().tolist())
selected_neighbourhood = st.sidebar.selectbox("Neighbourhood", neighbourhood_options)

room_type_options = ["All"] + sorted(df["room_type"].dropna().unique().tolist())
selected_room_type = st.sidebar.selectbox("Room Type", room_type_options)

source_options = ["All"] + sorted(df["source"].dropna().unique().tolist())
selected_source = st.sidebar.selectbox("Source", source_options)

min_price = float(df["price"].min())
max_price = float(df["price"].max())

selected_price_range = st.sidebar.slider(
    "Price Range",
    min_value=min_price,
    max_value=max_price if max_price > min_price else min_price + 1.0,
    value=(min_price, max_price if max_price > min_price else min_price + 1.0)
)

selected_availability_range = st.sidebar.slider(
    "Availability Range (days)",
    min_value=int(df["availability_365"].min()),
    max_value=int(df["availability_365"].max()) if int(df["availability_365"].max()) > int(df["availability_365"].min()) else int(df["availability_365"].min()) + 1,
    value=(
        int(df["availability_365"].min()),
        int(df["availability_365"].max()) if int(df["availability_365"].max()) > int(df["availability_365"].min()) else int(df["availability_365"].min()) + 1
    )
)

top_n = st.sidebar.slider("Top Neighbourhoods to Show", 5, 25, 10)

# -----------------------------
# APPLY FILTERS
# -----------------------------
filtered_df = df.copy()

if selected_neighbourhood != "All":
    filtered_df = filtered_df[filtered_df["neighbourhood"] == selected_neighbourhood]

if selected_room_type != "All":
    filtered_df = filtered_df[filtered_df["room_type"] == selected_room_type]

if selected_source != "All":
    filtered_df = filtered_df[filtered_df["source"] == selected_source]

filtered_df = filtered_df[
    (filtered_df["price"] >= selected_price_range[0]) &
    (filtered_df["price"] <= selected_price_range[1]) &
    (filtered_df["availability_365"] >= selected_availability_range[0]) &
    (filtered_df["availability_365"] <= selected_availability_range[1])
]

if filtered_df.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# -----------------------------
# KPI SECTION
# -----------------------------
st.markdown("## 📌 Overview")

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric("Total Listings", len(filtered_df))

with c2:
    st.metric("Average Price", f"${filtered_df['price'].mean():,.2f}")

with c3:
    st.metric("Highest Price", f"${filtered_df['price'].max():,.2f}")

with c4:
    st.metric("Average Availability", f"{filtered_df['availability_365'].mean():.0f} days")

st.markdown("---")

# -----------------------------
# ADVANCED ANALYTICS LAYER
# -----------------------------
def classify_segment(price):
    if price < 100:
        return "Budget"
    elif price < 200:
        return "Mid-range"
    return "Premium"

filtered_df["market_segment"] = filtered_df["price"].apply(classify_segment)

def classify_supply(avail):
    if avail < 100:
        return "Low Availability"
    elif avail < 250:
        return "Moderate Availability"
    return "High Availability"

filtered_df["supply_level"] = filtered_df["availability_365"].apply(classify_supply)

filtered_df["efficiency_score"] = filtered_df["price"] / (filtered_df["availability_365"] + 1)

price_std = filtered_df["price"].std()
if pd.isna(price_std):
    price_std = 0

if price_std < 25:
    market_health = "Stable Market"
    market_health_comment = "Prices are closely clustered, suggesting a relatively stable market."
elif price_std < 75:
    market_health = "Moderately Dynamic Market"
    market_health_comment = "Prices vary to a moderate degree, showing some market differentiation."
else:
    market_health = "Highly Segmented Market"
    market_health_comment = "Prices vary widely, indicating distinct premium and budget sub-markets."

segment_summary = (
    filtered_df.groupby("market_segment", as_index=False)
    .agg(
        listing_count=("id", "count"),
        avg_price=("price", "mean"),
        avg_availability=("availability_365", "mean"),
        avg_efficiency_score=("efficiency_score", "mean")
    )
)

segment_summary["share_pct"] = (
    segment_summary["listing_count"] / segment_summary["listing_count"].sum()
) * 100

segment_summary["avg_price"] = segment_summary["avg_price"].round(2)
segment_summary["avg_availability"] = segment_summary["avg_availability"].round(1)
segment_summary["avg_efficiency_score"] = segment_summary["avg_efficiency_score"].round(3)
segment_summary["share_pct"] = segment_summary["share_pct"].round(1)

supply_summary = (
    filtered_df.groupby("supply_level", as_index=False)
    .agg(
        listing_count=("id", "count"),
        avg_price=("price", "mean")
    )
)

supply_summary["avg_price"] = supply_summary["avg_price"].round(2)

best_efficiency = filtered_df.loc[filtered_df["efficiency_score"].idxmin()]
worst_efficiency = filtered_df.loc[filtered_df["efficiency_score"].idxmax()]

premium_df = filtered_df[filtered_df["market_segment"] == "Premium"].copy()
if not premium_df.empty:
    premium_area = (
        premium_df.groupby("neighbourhood")["price"]
        .mean()
        .sort_values(ascending=False)
        .index[0]
    )
else:
    premium_area = "Not enough premium data"

competitive_df = (
    filtered_df.groupby("neighbourhood", as_index=False)
    .agg(
        avg_price=("price", "mean"),
        avg_availability=("availability_365", "mean"),
        listing_count=("id", "count")
    )
)

competitive_df = competitive_df.sort_values(
    by=["avg_availability", "avg_price"],
    ascending=[False, True]
)

most_competitive_area = competitive_df.iloc[0]["neighbourhood"] if not competitive_df.empty else "N/A"

st.markdown("## 🧠 Advanced Market Signals")

a1, a2, a3, a4 = st.columns(4)

with a1:
    st.metric("Market Condition", market_health)

with a2:
    st.metric("Lowest Efficiency Score", f"{best_efficiency['efficiency_score']:.3f}")

with a3:
    st.metric("Top Premium Area", premium_area)

with a4:
    st.metric("Most Competitive Area", most_competitive_area)

st.caption(market_health_comment)

st.markdown("---")

# -----------------------------
# MARKET SEGMENTATION
# -----------------------------
st.markdown("## 🧩 Market Segmentation")

with st.popover("ℹ️ What does this section show?"):
    st.write(
        "This section groups listings into Budget, Mid-range, and Premium segments using price bands. "
        "It helps reveal the structure of the market rather than just individual price values."
    )

seg_col1, seg_col2 = st.columns([1.1, 0.9])

with seg_col1:
    fig_segment = px.bar(
        segment_summary,
        x="market_segment",
        y="listing_count",
        text="share_pct",
        title="Listing Count by Market Segment",
        color="market_segment",
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    fig_segment.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Listings: %{y}<br>"
            "Share: %{text:.1f}%<extra></extra>"
        )
    )

    fig_segment.update_layout(
        template="plotly_white",
        title_font_size=20,
        xaxis_title="Market Segment",
        yaxis_title="Number of Listings",
        height=450,
        showlegend=False
    )

    st.plotly_chart(fig_segment, use_container_width=True)

with seg_col2:
    st.dataframe(
        segment_summary[[
            "market_segment",
            "listing_count",
            "share_pct",
            "avg_price",
            "avg_availability",
            "avg_efficiency_score"
        ]],
        use_container_width=True
    )

st.caption(
    "Market segmentation helps distinguish whether the filtered market is dominated by budget, mid-range, or premium listings."
)

st.markdown("---")

# -----------------------------
# SUPPLY VS DEMAND PROXY
# -----------------------------
st.markdown("## ⚖️ Supply vs Demand Signals")

with st.popover("ℹ️ What does this section show?"):
    st.write(
        "Availability is used here as a proxy indicator. Higher availability may suggest greater supply or lower turnover, "
        "while lower availability may suggest tighter supply or stronger demand."
    )

svd_col1, svd_col2 = st.columns(2)

with svd_col1:
    fig_supply = px.bar(
        supply_summary,
        x="supply_level",
        y="listing_count",
        text="listing_count",
        title="Listings by Supply Level",
        color="supply_level",
        color_discrete_sequence=["#54A24B", "#ECA82C", "#E45756"]
    )

    fig_supply.update_traces(
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Listings: %{y}<extra></extra>"
    )

    fig_supply.update_layout(
        template="plotly_white",
        title_font_size=20,
        xaxis_title="Supply Level",
        yaxis_title="Number of Listings",
        height=450,
        showlegend=False
    )

    st.plotly_chart(fig_supply, use_container_width=True)

with svd_col2:
    supply_neigh_df = (
        filtered_df.groupby("neighbourhood", as_index=False)
        .agg(
            avg_availability=("availability_365", "mean"),
            avg_price=("price", "mean")
        )
        .sort_values(by="avg_availability", ascending=False)
        .head(10)
    )

    fig_supply_scatter = px.scatter(
        supply_neigh_df,
        x="avg_availability",
        y="avg_price",
        text="neighbourhood",
        title="Neighbourhood Supply Positioning",
        size="avg_price",
        color="avg_price",
        color_continuous_scale="Blues",
        size_max=24
    )

    fig_supply_scatter.update_traces(
        textposition="top center",
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Avg Availability: %{x:.1f} days<br>"
            "Avg Price: $%{y:,.2f}<extra></extra>"
        )
    )

    fig_supply_scatter.update_layout(
        template="plotly_white",
        title_font_size=20,
        xaxis_title="Average Availability (days)",
        yaxis_title="Average Price ($)",
        height=450,
        coloraxis_showscale=False
    )

    st.plotly_chart(fig_supply_scatter, use_container_width=True)

st.caption(
    "This section helps interpret which areas appear more competitive, more constrained, or more saturated based on availability patterns."
)

st.markdown("---")

# -----------------------------
# EFFICIENCY SCORE
# -----------------------------
st.markdown("## 🎯 Value Efficiency Analysis")

with st.popover("ℹ️ What does efficiency score mean?"):
    st.write(
        "The efficiency score is calculated as price divided by availability plus one. "
        "A lower score may suggest better value relative to availability, while a higher score may indicate more premium pricing."
    )

eff_col1, eff_col2 = st.columns(2)

with eff_col1:
    best_df = filtered_df.nsmallest(10, "efficiency_score")[
        ["property_name", "neighbourhood", "room_type", "price", "availability_365", "efficiency_score"]
    ].copy()
    best_df["price"] = best_df["price"].round(2)
    best_df["efficiency_score"] = best_df["efficiency_score"].round(3)

    st.markdown("### Top 10 Best Value Listings")
    st.dataframe(best_df, use_container_width=True)

with eff_col2:
    worst_df = filtered_df.nlargest(10, "efficiency_score")[
        ["property_name", "neighbourhood", "room_type", "price", "availability_365", "efficiency_score"]
    ].copy()
    worst_df["price"] = worst_df["price"].round(2)
    worst_df["efficiency_score"] = worst_df["efficiency_score"].round(3)

    st.markdown("### Top 10 Highest Premium Listings")
    st.dataframe(worst_df, use_container_width=True)

st.caption(
    "Efficiency scoring provides a simple custom KPI to distinguish lower-cost high-availability listings from more premium-positioned options."
)

st.markdown("---")

# -----------------------------
# CHART 1 — AVG PRICE BY NEIGHBOURHOOD
# -----------------------------
st.markdown("## 📍 Average Price by Neighbourhood")

with st.popover("ℹ️ What does this graph show?"):
    st.write(
        "This horizontal bar chart compares average prices across neighbourhoods. "
        "Using currency labels makes it easier to spot premium areas quickly."
    )

neigh_df = (
    filtered_df.groupby("neighbourhood", as_index=False)["price"]
    .mean()
    .sort_values(by="price", ascending=False)
    .head(top_n)
)

fig1 = px.bar(
    neigh_df,
    x="price",
    y="neighbourhood",
    orientation="h",
    text="price",
    title="Top Neighbourhoods by Average Price",
    color="price",
    color_continuous_scale="Blues"
)

fig1.update_traces(
    texttemplate="$%{text:,.2f}",
    textposition="outside",
    hovertemplate="<b>%{y}</b><br>Average Price: $%{x:,.2f}<extra></extra>"
)

fig1.update_layout(
    template="plotly_white",
    title_font_size=20,
    xaxis_title="Average Price ($)",
    yaxis_title="Neighbourhood",
    height=550,
    coloraxis_showscale=False
)

st.plotly_chart(fig1, use_container_width=True)

st.caption("This chart highlights the neighbourhoods with the highest average prices in the current filtered view.")

st.markdown("---")

# -----------------------------
# CHART 2 — AVG PRICE BY ROOM TYPE
# -----------------------------
st.markdown("## 🏠 Average Price by Room Type")

with st.popover("ℹ️ Why might only 2 room types appear here?"):
    st.write(
        "This chart only shows room types that exist in the current filtered data. "
        "If only 2 room types appear, your selected filters currently include only those two categories."
    )

room_price_df = (
    filtered_df.groupby("room_type", as_index=False)["price"]
    .mean()
    .sort_values(by="price", ascending=False)
)

# 🔥 NEW LOGIC (THIS IS THE IMPORTANT PART)
overall_avg_price = room_price_df["price"].mean()
room_price_df["difference_from_avg"] = room_price_df["price"] - overall_avg_price

fig2 = px.bar(
    room_price_df,
    x="room_type",
    y="difference_from_avg",
    text="price",
    title="Room Type Price Difference from Overall Average",
    color="room_type",
    color_discrete_sequence=px.colors.qualitative.Set2
)

fig2.update_traces(
    texttemplate="$%{text:,.2f}",
    textposition="outside",
    hovertemplate=(
        "<b>%{x}</b><br>"
        "Average Price: $%{text:,.2f}<br>"
        "Difference from Overall Avg: %{y:.2f}<extra></extra>"
    )
)

fig2.update_layout(
    template="plotly_white",
    title_font_size=20,
    xaxis_title="Room Type",
    yaxis_title="Difference from Overall Average ($)",
    height=500,
    showlegend=False
)

st.plotly_chart(fig2, use_container_width=True)

st.caption(
    "This chart shows how each room type differs from the overall average price, making small price differences easier to interpret."
)

st.markdown("---")

# -----------------------------
# CHART 3 — ROOM TYPE SHARE
# -----------------------------
st.markdown("## 🥧 Room Type Market Share")

with st.popover("ℹ️ What does this graph show?"):
    st.write(
        "This donut chart shows the percentage share of listings by room type. "
        "Percentages are more meaningful here than prices because the chart represents market composition."
    )

room_share_df = (
    filtered_df["room_type"]
    .value_counts()
    .reset_index()
)
room_share_df.columns = ["room_type", "listing_count"]
room_share_df["share_pct"] = (room_share_df["listing_count"] / room_share_df["listing_count"].sum()) * 100

fig3 = px.pie(
    room_share_df,
    names="room_type",
    values="listing_count",
    hole=0.55,
    title="Listing Share by Room Type",
    color="room_type",
    color_discrete_sequence=px.colors.qualitative.Pastel
)

fig3.update_traces(
    textinfo="percent+label",
    hovertemplate="<b>%{label}</b><br>Listings: %{value}<br>Share: %{percent}<extra></extra>"
)

fig3.update_layout(
    template="plotly_white",
    title_font_size=20,
    height=550
)

st.plotly_chart(fig3, use_container_width=True)

st.caption("This chart shows how much each room type contributes to the overall listing mix.")

st.markdown("---")

# -----------------------------
# CHART 4 — PRICE DISTRIBUTION
# -----------------------------
st.markdown("## 💰 Price Distribution")

with st.popover("ℹ️ What does this graph show?"):
    st.write(
        "This histogram shows where most listing prices are concentrated. "
        "It is useful for identifying common price bands and whether the market is tightly clustered."
    )

fig4 = px.histogram(
    filtered_df,
    x="price",
    nbins=30,
    title="Distribution of Property Prices",
    color_discrete_sequence=["#4C78A8"]
)

fig4.update_traces(
    hovertemplate="Price Band: %{x}<br>Listings: %{y}<extra></extra>"
)

fig4.update_layout(
    template="plotly_white",
    title_font_size=20,
    xaxis_title="Price ($)",
    yaxis_title="Number of Listings",
    height=500
)

st.plotly_chart(fig4, use_container_width=True)

st.caption("This graph helps reveal whether listings cluster around budget, mid-range, or premium pricing levels.")

st.markdown("---")

# -----------------------------
# CHART 5 — BOX PLOT
# -----------------------------
st.markdown("## 📦 Price Spread by Room Type")

with st.popover("ℹ️ What does this graph show?"):
    st.write(
        "This box plot compares price spread within each room type. "
        "It highlights the median, variation, and extreme values for each category."
    )

fig5 = px.box(
    filtered_df,
    x="room_type",
    y="price",
    color="room_type",
    points="outliers",
    title="Price Variation by Room Type",
    color_discrete_sequence=px.colors.qualitative.Set2
)

fig5.update_traces(
    hovertemplate="Room Type: %{x}<br>Price: $%{y:,.2f}<extra></extra>"
)

fig5.update_layout(
    template="plotly_white",
    title_font_size=20,
    xaxis_title="Room Type",
    yaxis_title="Price ($)",
    height=500,
    showlegend=False
)

st.plotly_chart(fig5, use_container_width=True)

st.caption("This chart shows which room types have more stable pricing and which have wider variation.")

st.markdown("---")

# -----------------------------
# CHART 6 — PRICE VS AVAILABILITY
# -----------------------------
st.markdown("## 🔍 Price vs Availability")

with st.popover("ℹ️ What does this graph show?"):
    st.write(
        "This bubble chart explores the relationship between price and availability. "
        "Bubble size reflects minimum nights, so you can see more than one variable at once."
    )

fig6 = px.scatter(
    filtered_df,
    x="availability_365",
    y="price",
    color="room_type",
    size="minimum_nights",
    hover_data=["property_name", "neighbourhood", "source"],
    title="Price vs Availability",
    color_discrete_sequence=px.colors.qualitative.Set2,
    size_max=22
)

fig6.update_traces(
    hovertemplate=(
        "<b>%{customdata[0]}</b><br>"
        "Neighbourhood: %{customdata[1]}<br>"
        "Source: %{customdata[2]}<br>"
        "Availability: %{x} days<br>"
        "Price: $%{y:,.2f}<extra></extra>"
    )
)

fig6.update_layout(
    template="plotly_white",
    title_font_size=20,
    xaxis_title="Availability (days)",
    yaxis_title="Price ($)",
    height=550
)

st.plotly_chart(fig6, use_container_width=True)

st.caption("This chart helps identify whether more expensive properties tend to be more or less available.")

st.markdown("---")

# -----------------------------
# CHART 7 — HEATMAP
# -----------------------------
st.markdown("## 🌡️ Heatmap: Average Price by Neighbourhood and Room Type")

with st.popover("ℹ️ What does this graph show?"):
    st.write(
        "This heatmap makes small pricing differences easier to notice. "
        "Darker cells indicate higher average prices for a room type in a neighbourhood."
    )

heatmap_df = (
    filtered_df.groupby(["neighbourhood", "room_type"])["price"]
    .mean()
    .reset_index()
)

if not heatmap_df.empty:
    fig7 = px.density_heatmap(
        heatmap_df,
        x="room_type",
        y="neighbourhood",
        z="price",
        histfunc="avg",
        text_auto=".2f",
        color_continuous_scale="YlGnBu",
        title="Average Price Heatmap"
    )

    fig7.update_traces(
        hovertemplate=(
            "Room Type: %{x}<br>"
            "Neighbourhood: %{y}<br>"
            "Average Price: $%{z:,.2f}<extra></extra>"
        )
    )

    fig7.update_layout(
        template="plotly_white",
        title_font_size=20,
        xaxis_title="Room Type",
        yaxis_title="Neighbourhood",
        height=600
    )

    st.plotly_chart(fig7, use_container_width=True)

    st.caption("This heatmap is useful when prices are close, because color intensity makes subtle differences more visible.")
else:
    st.info("Not enough data to display the heatmap.")

st.markdown("---")

# -----------------------------
# DYNAMIC INSIGHTS
# -----------------------------
st.markdown("## 💡 Dynamic Insights")

avg_price = round(filtered_df["price"].mean(), 2)
max_price = round(filtered_df["price"].max(), 2)
min_price_filtered = round(filtered_df["price"].min(), 2)
avg_availability = round(filtered_df["availability_365"].mean(), 1)

top_neighbourhood = (
    filtered_df.groupby("neighbourhood")["price"]
    .mean()
    .sort_values(ascending=False)
    .index[0]
)

top_room_type = (
    filtered_df.groupby("room_type")["price"]
    .mean()
    .sort_values(ascending=False)
    .index[0]
)

most_common_room_type = filtered_df["room_type"].value_counts().index[0]
largest_segment = segment_summary.sort_values(by="listing_count", ascending=False).iloc[0]["market_segment"]

corr_value = filtered_df[["price", "availability_365"]].corr().iloc[0, 1]
if pd.isna(corr_value):
    corr_value = 0

if corr_value > 0.2:
    relationship_comment = "Higher-priced listings also tend to have higher availability, which may suggest some premium listings remain on the market longer."
elif corr_value < -0.2:
    relationship_comment = "Higher-priced listings tend to have lower availability, which may indicate stronger premium demand or tighter supply."
else:
    relationship_comment = "There is no strong visible relationship between price and availability in the current filtered view."

st.markdown(f"""
- The current filtered view contains **{len(filtered_df)} listings**.
- The market is currently classified as **{market_health}**.
- The **average price** is **${avg_price:,.2f}**, while prices range from **${min_price_filtered:,.2f}** to **${max_price:,.2f}**.
- **{top_neighbourhood}** is the highest-priced neighbourhood in the current selection.
- **{top_room_type}** has the highest average price among the selected room types.
- The most common room type in this view is **{most_common_room_type}**.
- The dominant market segment is **{largest_segment}**.
- Average availability is **{avg_availability:.1f} days**.
- **{premium_area}** appears to be the strongest premium zone in the current filtered data.
- **{most_competitive_area}** appears to be the most competitive area based on higher supply and lower relative pricing.
- {relationship_comment}
""")

st.markdown("---")

# -----------------------------
# COMPARISON ANALYTICS
# -----------------------------
st.markdown("## ⚖️ Comparison Analytics")

comparison_mode = st.radio(
    "Compare by:",
    ["Neighbourhood", "Room Type"],
    horizontal=True
)

if comparison_mode == "Neighbourhood":
    compare_options = sorted(filtered_df["neighbourhood"].dropna().unique().tolist())

    if len(compare_options) >= 2:
        col_a, col_b = st.columns(2)

        with col_a:
            compare_1 = st.selectbox("Select First Neighbourhood", compare_options, key="cmp_neigh_1")

        with col_b:
            default_index = 1 if len(compare_options) > 1 else 0
            compare_2 = st.selectbox("Select Second Neighbourhood", compare_options, index=default_index, key="cmp_neigh_2")

        comp_df = filtered_df[filtered_df["neighbourhood"].isin([compare_1, compare_2])].copy()

        summary_df = (
            comp_df.groupby("neighbourhood", as_index=False)
            .agg(
                avg_price=("price", "mean"),
                avg_availability=("availability_365", "mean"),
                listing_count=("id", "count")
            )
        )

        summary_df["avg_price"] = summary_df["avg_price"].round(2)
        summary_df["avg_availability"] = summary_df["avg_availability"].round(1)

        st.dataframe(summary_df, use_container_width=True)

        fig_compare = px.bar(
            summary_df.melt(
                id_vars="neighbourhood",
                value_vars=["avg_price", "avg_availability", "listing_count"],
                var_name="Metric",
                value_name="Value"
            ),
            x="Metric",
            y="Value",
            color="neighbourhood",
            barmode="group",
            title="Neighbourhood Comparison"
        )

        fig_compare.update_traces(
            hovertemplate="<b>%{fullData.name}</b><br>%{x}: %{y:,.2f}<extra></extra>"
        )

        fig_compare.update_layout(
            template="plotly_white",
            title_font_size=20,
            height=500,
            yaxis_title="Value"
        )

        st.plotly_chart(fig_compare, use_container_width=True)
    else:
        st.info("At least two neighbourhoods are needed for comparison.")

else:
    compare_options = sorted(filtered_df["room_type"].dropna().unique().tolist())

    if len(compare_options) >= 2:
        col_a, col_b = st.columns(2)

        with col_a:
            compare_1 = st.selectbox("Select First Room Type", compare_options, key="cmp_room_1")

        with col_b:
            default_index = 1 if len(compare_options) > 1 else 0
            compare_2 = st.selectbox("Select Second Room Type", compare_options, index=default_index, key="cmp_room_2")

        comp_df = filtered_df[filtered_df["room_type"].isin([compare_1, compare_2])].copy()

        summary_df = (
            comp_df.groupby("room_type", as_index=False)
            .agg(
                avg_price=("price", "mean"),
                avg_availability=("availability_365", "mean"),
                listing_count=("id", "count")
            )
        )

        summary_df["avg_price"] = summary_df["avg_price"].round(2)
        summary_df["avg_availability"] = summary_df["avg_availability"].round(1)

        st.dataframe(summary_df, use_container_width=True)

        fig_compare = px.bar(
            summary_df.melt(
                id_vars="room_type",
                value_vars=["avg_price", "avg_availability", "listing_count"],
                var_name="Metric",
                value_name="Value"
            ),
            x="Metric",
            y="Value",
            color="room_type",
            barmode="group",
            title="Room Type Comparison",
            color_discrete_sequence=px.colors.qualitative.Set2
        )

        fig_compare.update_traces(
            hovertemplate="<b>%{fullData.name}</b><br>%{x}: %{y:,.2f}<extra></extra>"
        )

        fig_compare.update_layout(
            template="plotly_white",
            title_font_size=20,
            height=500,
            yaxis_title="Value"
        )

        st.plotly_chart(fig_compare, use_container_width=True)
    else:
        st.info("At least two room types are needed for comparison.")

st.markdown("---")

# -----------------------------
# DATA PREVIEW
# -----------------------------
st.markdown("## 📋 Filtered Data Preview")

preview_cols = [
    col for col in [
        "id", "property_name", "neighbourhood", "room_type",
        "price", "availability_365", "minimum_nights", "source",
        "market_segment", "supply_level", "efficiency_score"
    ] if col in filtered_df.columns
]

preview_df = filtered_df[preview_cols].copy()
if "efficiency_score" in preview_df.columns:
    preview_df["efficiency_score"] = preview_df["efficiency_score"].round(3)

st.dataframe(preview_df, use_container_width=True)

st.markdown("---")

# -----------------------------
# RECOMMENDATIONS
# -----------------------------
st.markdown("## 🎯 Data-Driven Recommendations")

high_availability_df = filtered_df.sort_values(by="availability_365", ascending=False)
low_price_df = filtered_df.sort_values(by="price")

high_supply_area = high_availability_df.iloc[0]["neighbourhood"]
low_price_area = low_price_df.iloc[0]["neighbourhood"]

st.markdown(f"""
### 📌 Key Recommendations

- **Premium Investment Opportunity:**  
  **{premium_area}** shows the strongest premium positioning in the current filtered view.

- **High-Value Room Category:**  
  **{top_room_type}** commands the highest average pricing, suggesting stronger revenue potential per listing.

- **High Supply Zone:**  
  **{high_supply_area}** shows very high availability, which may indicate stronger competition or a more saturated local segment.

- **Affordable Entry Segment:**  
  **{low_price_area}** appears to offer lower pricing, making it more suitable for budget-oriented strategies.

💡 **Insight:** The strongest decisions should balance price level, availability, competition, and segment type rather than relying on price alone.
""")

st.markdown("---")

# -----------------------------
# ETHICS & LIMITATIONS
# -----------------------------
st.markdown("## ⚖️ Ethical Considerations & Limitations")

st.markdown("""
### 📊 Data Limitations
- The platform combines dataset listings with admin-added and override records.
- Analytical quality depends on the completeness and consistency of available data.
- Prices shown may not reflect real-time market movement.

### ⚠️ Analytical Limitations
- Insights are based on descriptive and comparative analytics, not predictive forecasting.
- Results may change meaningfully when filters are adjusted.

### 🧠 Responsible Use
- The platform is designed to support interpretation and decision-making.
- It should not be treated as guaranteed financial, investment, or rental advice.

💡 **Conclusion:** UrbanStay provides strong analytical guidance, but users should still consider external market context and professional judgement.
""")