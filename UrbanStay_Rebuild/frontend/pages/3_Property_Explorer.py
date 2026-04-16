import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Property Explorer", layout="wide")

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

        .property-card {
            background: #ffffff;
            border: 1px solid #ececec;
            border-radius: 18px;
            padding: 18px;
            margin-bottom: 20px;
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.05);
        }

        .property-title {
            font-size: 24px;
            font-weight: 700;
            margin-bottom: 10px;
            color: #1f2937;
        }

        .property-meta {
            font-size: 17px;
            color: #4b5563;
            margin-bottom: 6px;
        }

        .property-price {
            font-size: 22px;
            font-weight: 700;
            color: #111827;
            margin-top: 10px;
            margin-bottom: 10px;
        }

        .property-desc {
            font-size: 17px;
            color: #374151;
            margin-top: 10px;
        }

        img {
            border-radius: 14px;
        }
    </style>
""", unsafe_allow_html=True)

st.title("🏠 Property Explorer")
st.write("Browse and filter property listings.")

API_URL = "http://127.0.0.1:5000"

# -----------------------------
# LOAD FAVORITES FROM BACKEND
# -----------------------------
def load_favorites():
    try:
        response = requests.get(f"{API_URL}/favorites")
        response.raise_for_status()
        data = response.json()
        return data if isinstance(data, list) else []
    except Exception:
        return []

if "favorites" not in st.session_state:
    st.session_state.favorites = load_favorites()

# -----------------------------
# LOAD ALL PROPERTIES
# -----------------------------
try:
    response = requests.get(f"{API_URL}/all-properties")
    response.raise_for_status()
    properties = response.json()
    df = pd.DataFrame(properties) if properties else pd.DataFrame()
except Exception as e:
    df = pd.DataFrame()
    st.error(f"⚠️ Could not load properties from backend: {e}")

if df.empty:
    st.warning("No properties available.")
    st.stop()

# -----------------------------
# CLEAN / STANDARDISE COLUMNS
# -----------------------------
expected_defaults = {
    "id": None,
    "property_name": "Untitled Property",
    "neighbourhood": "Unknown",
    "room_type": "Unknown",
    "price": 0,
    "minimum_nights": 1,
    "availability_365": 0,
    "description": "",
    "image_url": "",
    "owner_name": "Unknown Owner",
    "original_listing_id": None,
}

for col, default_value in expected_defaults.items():
    if col not in df.columns:
        df[col] = default_value

df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)
df["minimum_nights"] = pd.to_numeric(df["minimum_nights"], errors="coerce").fillna(1).astype(int)
df["availability_365"] = pd.to_numeric(df["availability_365"], errors="coerce").fillna(0).astype(int)

df["property_name"] = df["property_name"].fillna("Untitled Property").astype(str)
df["neighbourhood"] = df["neighbourhood"].fillna("Unknown").astype(str)
df["room_type"] = df["room_type"].fillna("Unknown").astype(str)
df["description"] = df["description"].fillna("").astype(str)
df["owner_name"] = df["owner_name"].fillna("Unknown Owner").astype(str)
df["image_url"] = df["image_url"].fillna("").astype(str)

df = df[df["id"].notna()].copy()
df["id"] = pd.to_numeric(df["id"], errors="coerce")
df = df[df["id"].notna()].copy()
df["id"] = df["id"].astype(int)

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("Filter Properties")

search_text = st.sidebar.text_input("Search by Property Name")

neighbourhood_options = ["All"] + sorted(df["neighbourhood"].dropna().unique().tolist())
selected_neighbourhood = st.sidebar.selectbox("Neighbourhood", neighbourhood_options)

room_type_options = ["All"] + sorted(df["room_type"].dropna().unique().tolist())
selected_room_type = st.sidebar.selectbox("Room Type", room_type_options)

min_price = float(df["price"].min()) if not df.empty else 0.0
max_price = float(df["price"].max()) if not df.empty else 1000.0

selected_price_range = st.sidebar.slider(
    "Price Range",
    min_value=float(min_price),
    max_value=float(max_price) if max_price > min_price else float(min_price + 1),
    value=(float(min_price), float(max_price) if max_price > min_price else float(min_price + 1)),
)

show_only_favorites = st.sidebar.checkbox("Show Favorites Only")

sort_option = st.sidebar.selectbox(
    "Sort By",
    [
        "Price: Low to High",
        "Price: High to Low",
        "Availability: High to Low",
        "Minimum Nights: Low to High",
        "Property Name: A to Z",
    ]
)

# -----------------------------
# FILTER DATA
# -----------------------------
filtered_df = df.copy()

if search_text.strip():
    filtered_df = filtered_df[
        filtered_df["property_name"].str.contains(search_text, case=False, na=False)
    ]

if selected_neighbourhood != "All":
    filtered_df = filtered_df[filtered_df["neighbourhood"] == selected_neighbourhood]

if selected_room_type != "All":
    filtered_df = filtered_df[filtered_df["room_type"] == selected_room_type]

filtered_df = filtered_df[
    (filtered_df["price"] >= selected_price_range[0]) &
    (filtered_df["price"] <= selected_price_range[1])
]

if show_only_favorites:
    filtered_df = filtered_df[filtered_df["id"].isin(st.session_state.favorites)]

# -----------------------------
# SORT DATA
# -----------------------------
if sort_option == "Price: Low to High":
    filtered_df = filtered_df.sort_values(by="price", ascending=True)
elif sort_option == "Price: High to Low":
    filtered_df = filtered_df.sort_values(by="price", ascending=False)
elif sort_option == "Availability: High to Low":
    filtered_df = filtered_df.sort_values(by="availability_365", ascending=False)
elif sort_option == "Minimum Nights: Low to High":
    filtered_df = filtered_df.sort_values(by="minimum_nights", ascending=True)
elif sort_option == "Property Name: A to Z":
    filtered_df = filtered_df.sort_values(by="property_name", ascending=True)

# -----------------------------
# SUMMARY
# -----------------------------
st.markdown("## 📊 Explorer Summary")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Total Visible Properties", len(filtered_df))

with c2:
    avg_visible_price = round(filtered_df["price"].mean(), 2) if not filtered_df.empty else 0
    st.metric("Average Visible Price", f"${avg_visible_price}")

with c3:
    st.metric("Favorites Saved", len(st.session_state.favorites))

st.markdown("---")

# -----------------------------
# PROPERTY LIST
# -----------------------------
st.markdown("## 🏘 Available Properties")

if filtered_df.empty:
    st.info("No properties match the selected filters.")
else:
    for _, row in filtered_df.iterrows():
        listing_id = int(row["id"])

        property_name = row["property_name"]
        neighbourhood = row["neighbourhood"]
        room_type = row["room_type"]
        price = row["price"]
        minimum_nights = row["minimum_nights"]
        availability = row["availability_365"]
        description = row["description"]
        owner_name = row["owner_name"]
        image_url = row["image_url"]
        original_listing_id = row["original_listing_id"]

        with st.container():
            st.markdown('<div class="property-card">', unsafe_allow_html=True)

            col1, col2 = st.columns([1, 2])

            with col1:
                if image_url.strip():
                    st.image(image_url, use_container_width=True)
                else:
                    st.image(
                        "https://via.placeholder.com/400x250.png?text=No+Image+Available",
                        use_container_width=True
                    )

            with col2:
                st.markdown(
                    f'<div class="property-title">{property_name}</div>',
                    unsafe_allow_html=True
                )

                st.markdown(
                    f'<div class="property-meta"><b>Neighbourhood:</b> {neighbourhood}</div>',
                    unsafe_allow_html=True
                )
                st.markdown(
                    f'<div class="property-meta"><b>Room Type:</b> {room_type}</div>',
                    unsafe_allow_html=True
                )
                st.markdown(
                    f'<div class="property-meta"><b>Owner:</b> {owner_name}</div>',
                    unsafe_allow_html=True
                )
                st.markdown(
                    f'<div class="property-meta"><b>Minimum Nights:</b> {minimum_nights}</div>',
                    unsafe_allow_html=True
                )
                st.markdown(
                    f'<div class="property-meta"><b>Availability:</b> {availability} days</div>',
                    unsafe_allow_html=True
                )

                if pd.notna(original_listing_id):
                    st.markdown(
                        f'<div class="property-meta"><b>Override Of Dataset Listing:</b> {int(original_listing_id)}</div>',
                        unsafe_allow_html=True
                    )

                st.markdown(
                    f'<div class="property-price">💲 ${round(price, 2)}</div>',
                    unsafe_allow_html=True
                )

                if description.strip():
                    st.markdown(
                        f'<div class="property-desc">{description}</div>',
                        unsafe_allow_html=True
                    )

                if listing_id in st.session_state.favorites:
                    favorite_label = "💖 Remove from Favorites"
                else:
                    favorite_label = "🤍 Add to Favorites"

                if st.button(favorite_label, key=f"fav_{listing_id}"):
                    try:
                        if listing_id in st.session_state.favorites:
                            response = requests.delete(f"{API_URL}/favorites/{listing_id}")
                            response.raise_for_status()
                            st.session_state.favorites.remove(listing_id)
                        else:
                            response = requests.post(f"{API_URL}/favorites/{listing_id}")
                            response.raise_for_status()
                            st.session_state.favorites.append(listing_id)

                        st.rerun()

                    except Exception as e:
                        st.error(f"Favorite update failed: {e}")

            st.markdown("</div>", unsafe_allow_html=True)