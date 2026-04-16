import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Admin Panel", layout="wide")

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

        .metric-box {
            background: #ffffff;
            border: 1px solid #ececec;
            border-radius: 16px;
            padding: 18px;
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.05);
            text-align: center;
            margin-bottom: 10px;
        }

        .metric-label {
            font-size: 15px;
            color: #666;
            margin-bottom: 6px;
        }

        .metric-value {
            font-size: 30px;
            font-weight: 700;
            color: #1f2937;
        }
    </style>
""", unsafe_allow_html=True)

st.title("🛠 Admin Panel")
st.write("Manage your own property listings and override imported dataset properties.")

API_URL = "http://127.0.0.1:5000"

# -----------------------------
# LOAD ADMIN LISTINGS
# -----------------------------
try:
    response = requests.get(f"{API_URL}/owner-listings")
    listings = response.json()
    df = pd.DataFrame(listings) if listings else pd.DataFrame()
except Exception as e:
    df = pd.DataFrame()
    st.error(f"⚠️ Could not connect to backend: {e}")

# -----------------------------
# LOAD DATASET LISTINGS
# -----------------------------
try:
    dataset_response = requests.get(f"{API_URL}/dataset-properties")
    dataset_listings = dataset_response.json()
    df_dataset = pd.DataFrame(dataset_listings) if dataset_listings else pd.DataFrame()
except Exception as e:
    df_dataset = pd.DataFrame()
    st.warning(f"Could not load dataset listings: {e}")

# -----------------------------
# SUMMARY
# -----------------------------
st.markdown("## 📊 Admin Summary")

if not df.empty:
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    total_listings = len(df)
    avg_price = round(df["price"].mean(), 2) if not df["price"].isnull().all() else 0
    highest_price = round(df["price"].max(), 2) if not df["price"].isnull().all() else 0
    unique_areas = df["neighbourhood"].nunique() if "neighbourhood" in df.columns else 0

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">Total Admin Listings</div>
                <div class="metric-value">{total_listings}</div>
            </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">Average Price</div>
                <div class="metric-value">${avg_price}</div>
            </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">Highest Price</div>
                <div class="metric-value">${highest_price}</div>
            </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">Areas Covered</div>
                <div class="metric-value">{unique_areas}</div>
            </div>
        """, unsafe_allow_html=True)
else:
    st.info("No admin listings yet.")

st.markdown("---")

# -----------------------------
# ADD NEW LISTING
# -----------------------------
st.markdown("## ➕ Add New Listing")

with st.form("add_listing_form"):
    col1, col2 = st.columns(2)

    with col1:
        property_name = st.text_input("Property Name")
        owner_name = st.text_input("Owner Name")
        owner_email = st.text_input("Owner Email")
        neighbourhood = st.text_input("Neighbourhood")
        room_type = st.selectbox(
            "Room Type",
            ["Hotel room", "Private room", "Entire home/apt", "Shared room"]
        )

    with col2:
        price = st.number_input("Price", min_value=0.0, value=0.0)
        minimum_nights = st.number_input("Minimum Nights", min_value=1, value=1)
        availability = st.number_input("Availability (days)", min_value=0, value=0)
        image_url = st.text_input("Image URL")

    description = st.text_area("Description")

    submitted = st.form_submit_button("Add Listing")

    if submitted:
        payload = {
            "property_name": property_name,
            "owner_name": owner_name,
            "owner_email": owner_email,
            "neighbourhood": neighbourhood,
            "room_type": room_type,
            "price": float(price),
            "minimum_nights": int(minimum_nights),
            "availability_365": int(availability),
            "description": description,
            "image_url": image_url,
            "original_listing_id": None
        }

        response = requests.post(f"{API_URL}/owner-listings", json=payload)

        if response.status_code == 200:
            st.success("✅ Listing added successfully.")
            st.rerun()
        else:
            st.error(f"❌ Failed to add listing: {response.text}")

st.markdown("---")

# -----------------------------
# OVERRIDE DATASET LISTING
# -----------------------------
st.markdown("## 🔁 Override Dataset Listing")

if not df_dataset.empty:
    dataset_options = {
        f"{row['id']} | {row['neighbourhood']} | {row['room_type']} | ${row['price']}": row
        for _, row in df_dataset.iterrows()
    }

    selected_dataset_key = st.selectbox(
        "Select Dataset Property to Override",
        list(dataset_options.keys())
    )
    selected_dataset_row = dataset_options[selected_dataset_key]

    with st.form("override_dataset_form"):
        col1, col2 = st.columns(2)

        with col1:
            override_property_name = st.text_input(
                "Property Name",
                value=f"Dataset Property {int(selected_dataset_row['id'])}"
            )
            override_owner_name = st.text_input(
                "Owner Name",
                value=str(selected_dataset_row["host_name"]) if pd.notna(selected_dataset_row["host_name"]) else "Dataset Host"
            )
            override_owner_email = st.text_input("Owner Email")
            override_neighbourhood = st.text_input(
                "Neighbourhood",
                value=str(selected_dataset_row["neighbourhood"])
            )

            room_options = ["Hotel room", "Private room", "Entire home/apt", "Shared room"]
            current_room_type = str(selected_dataset_row["room_type"])
            current_index = room_options.index(current_room_type) if current_room_type in room_options else 0
            override_room_type = st.selectbox("Room Type", room_options, index=current_index)

        with col2:
            override_price = st.number_input(
                "Price",
                min_value=0.0,
                value=float(selected_dataset_row["price"])
            )
            override_minimum_nights = st.number_input("Minimum Nights", min_value=1, value=1)
            override_availability = st.number_input("Availability (days)", min_value=0, value=0)
            override_image_url = st.text_input("Image URL")

        override_description = st.text_area("Description", value="Overridden dataset property")

        override_submitted = st.form_submit_button("Create Override")

        if override_submitted:
            payload = {
                "property_name": override_property_name,
                "owner_name": override_owner_name,
                "owner_email": override_owner_email,
                "neighbourhood": override_neighbourhood,
                "room_type": override_room_type,
                "price": float(override_price),
                "minimum_nights": int(override_minimum_nights),
                "availability_365": int(override_availability),
                "description": override_description,
                "image_url": override_image_url,
                "original_listing_id": int(selected_dataset_row["id"])
            }

            response = requests.post(f"{API_URL}/owner-listings", json=payload)

            if response.status_code == 200:
                st.success("✅ Override created successfully.")
                st.rerun()
            else:
                st.error(f"❌ Failed to create override: {response.text}")
else:
    st.info("No dataset listings available to override.")

st.markdown("---")

# -----------------------------
# EDIT ADMIN LISTING
# -----------------------------
st.markdown("## ✏️ Edit Admin Listing")

if not df.empty:
    selected_id = st.selectbox("Select Admin Listing ID to Edit", df["id"].tolist())
    selected_row = df[df["id"] == selected_id].iloc[0]

    with st.form("edit_listing_form"):
        col1, col2 = st.columns(2)

        with col1:
            edit_property_name = st.text_input("Property Name", value=str(selected_row["property_name"]))
            edit_owner_name = st.text_input("Owner Name", value=str(selected_row["owner_name"]))
            edit_owner_email = st.text_input("Owner Email", value=str(selected_row["owner_email"]))
            edit_neighbourhood = st.text_input("Neighbourhood", value=str(selected_row["neighbourhood"]))

            room_options = ["Hotel room", "Private room", "Entire home/apt", "Shared room"]
            current_room_type = str(selected_row["room_type"])
            current_index = room_options.index(current_room_type) if current_room_type in room_options else 0
            edit_room_type = st.selectbox("Room Type", room_options, index=current_index)

        with col2:
            edit_price = st.number_input("Price", min_value=0.0, value=float(selected_row["price"]))
            edit_minimum_nights = st.number_input("Minimum Nights", min_value=1, value=int(selected_row["minimum_nights"]))
            edit_availability = st.number_input("Availability (days)", min_value=0, value=int(selected_row["availability_365"]))
            edit_image_url = st.text_input(
                "Image URL",
                value=str(selected_row["image_url"]) if pd.notna(selected_row["image_url"]) else ""
            )

        edit_description = st.text_area(
            "Description",
            value=str(selected_row["description"]) if pd.notna(selected_row["description"]) else ""
        )

        update_submitted = st.form_submit_button("Update Listing")

        if update_submitted:
            original_listing_id_value = None
            if "original_listing_id" in selected_row and pd.notna(selected_row["original_listing_id"]):
                original_listing_id_value = int(selected_row["original_listing_id"])

            payload = {
                "property_name": edit_property_name,
                "owner_name": edit_owner_name,
                "owner_email": edit_owner_email,
                "neighbourhood": edit_neighbourhood,
                "room_type": edit_room_type,
                "price": float(edit_price),
                "minimum_nights": int(edit_minimum_nights),
                "availability_365": int(edit_availability),
                "description": edit_description,
                "image_url": edit_image_url,
                "original_listing_id": original_listing_id_value
            }

            response = requests.put(
                f"{API_URL}/owner-listings/{selected_id}",
                json=payload
            )

            if response.status_code == 200:
                st.success("✅ Listing updated successfully.")
                st.rerun()
            else:
                st.error(f"❌ Failed to update listing: {response.text}")
else:
    st.info("No admin listings available to edit yet.")

st.markdown("---")

# -----------------------------
# EXISTING ADMIN LISTINGS
# -----------------------------
st.markdown("## 📋 Existing Admin Listings")

if not df.empty:
    preview_cols = [
        col for col in [
            "id", "property_name", "neighbourhood", "room_type",
            "price", "owner_name", "availability_365", "original_listing_id"
        ] if col in df.columns
    ]
    st.dataframe(df[preview_cols], use_container_width=True)
else:
    st.info("No admin listings yet.")

st.markdown("---")

# -----------------------------
# DELETE ADMIN LISTING
# -----------------------------
st.markdown("## 🗑 Delete Admin Listing")

if not df.empty:
    delete_id = st.selectbox("Select Admin Listing ID to Delete", df["id"].tolist(), key="delete_box")

    if st.button("Delete Listing"):
        response = requests.delete(f"{API_URL}/owner-listings/{delete_id}")

        if response.status_code == 200:
            st.success("✅ Deleted successfully.")
            st.rerun()
        else:
            st.error(f"❌ Delete failed: {response.text}")
else:
    st.info("No admin listings available to delete.")