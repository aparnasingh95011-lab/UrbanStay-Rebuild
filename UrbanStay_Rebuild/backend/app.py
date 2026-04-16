from flask import Flask, jsonify, request
from db import get_db_connection

app = Flask(__name__)


@app.route('/')
def home():
    return "UrbanStay Backend Running!"


@app.route('/test-db')
def test_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM listings;")
        result = cursor.fetchone()
        conn.close()

        return jsonify({
            "status": "success",
            "total_listings": result[0]
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route('/avg-price-neighbourhood')
def avg_price_neighbourhood():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        SELECT neighbourhood, ROUND(AVG(price), 2) AS avg_price
        FROM listings
        GROUP BY neighbourhood
        ORDER BY avg_price DESC
        """

        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()

        data = [{"neighbourhood": row[0], "avg_price": row[1]} for row in results]
        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/price-by-room-type')
def price_by_room_type():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        SELECT room_type, ROUND(AVG(price), 2) AS avg_price
        FROM listings
        GROUP BY room_type
        ORDER BY avg_price DESC
        """

        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()

        data = [{"room_type": row[0], "avg_price": row[1]} for row in results]
        return jsonify(data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/owner-listings', methods=['GET'])
def get_owner_listings():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM owner_listings ORDER BY id DESC"
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()

        return jsonify(results)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/owner-listings', methods=['POST'])
def add_owner_listing():
    try:
        data = request.json

        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO owner_listings
        (property_name, owner_name, owner_email, neighbourhood, room_type, price, minimum_nights, availability_365, description, image_url, original_listing_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            data['property_name'],
            data['owner_name'],
            data['owner_email'],
            data['neighbourhood'],
            data['room_type'],
            data['price'],
            data['minimum_nights'],
            data['availability_365'],
            data['description'],
            data['image_url'],
            data.get('original_listing_id')
        )

        cursor.execute(query, values)
        conn.commit()
        conn.close()

        return jsonify({"message": "Listing added successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/owner-listings/<int:listing_id>', methods=['PUT'])
def update_owner_listing(listing_id):
    try:
        data = request.json

        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        UPDATE owner_listings
        SET property_name = %s,
            owner_name = %s,
            owner_email = %s,
            neighbourhood = %s,
            room_type = %s,
            price = %s,
            minimum_nights = %s,
            availability_365 = %s,
            description = %s,
            image_url = %s,
            original_listing_id = %s
        WHERE id = %s
        """

        values = (
            data['property_name'],
            data['owner_name'],
            data['owner_email'],
            data['neighbourhood'],
            data['room_type'],
            data['price'],
            data['minimum_nights'],
            data['availability_365'],
            data['description'],
            data['image_url'],
            data.get('original_listing_id'),
            listing_id
        )

        cursor.execute(query, values)
        conn.commit()
        conn.close()

        return jsonify({"message": "Listing updated successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/owner-listings/<int:listing_id>', methods=['DELETE'])
def delete_owner_listing(listing_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = "DELETE FROM owner_listings WHERE id = %s"
        cursor.execute(query, (listing_id,))
        conn.commit()
        conn.close()

        return jsonify({"message": "Listing deleted successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/dataset-properties', methods=['GET'])
def get_dataset_properties():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
        SELECT id, host_name, neighbourhood, room_type, price
        FROM listings
        ORDER BY id DESC
        LIMIT 200
        """
        cursor.execute(query)
        results = cursor.fetchall()
        conn.close()

        return jsonify(results)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/all-properties', methods=['GET'])
def get_all_properties():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # STEP 1 — ADMIN / OWNER LISTINGS
        cursor.execute("SELECT * FROM owner_listings ORDER BY id DESC")
        admin_rows = cursor.fetchall()

        admin_properties = []
        override_ids = set()

        for row in admin_rows:
            original_listing_id = row.get("original_listing_id")

            property_data = {
                "id": row["id"],  # FIXED: use id, not listing_id
                "property_name": row.get("property_name") or f"Owner Listing {row['id']}",
                "neighbourhood": row.get("neighbourhood") or "Unknown",
                "room_type": row.get("room_type") or "Unknown",
                "price": float(row["price"]) if row.get("price") is not None else 0,
                "minimum_nights": int(row["minimum_nights"]) if row.get("minimum_nights") is not None else 1,
                "availability_365": int(row["availability_365"]) if row.get("availability_365") is not None else 0,
                "description": row.get("description") or "",
                "image_url": row.get("image_url") or "",
                "owner_name": row.get("owner_name") or "Unknown Owner",
                "owner_email": row.get("owner_email") or "",
                "original_listing_id": int(original_listing_id) if original_listing_id is not None else None,
                "source": "Admin"
            }

            admin_properties.append(property_data)

            if original_listing_id is not None:
                override_ids.add(int(original_listing_id))

        # STEP 2 — DATASET LISTINGS
        cursor.execute("SELECT * FROM listings ORDER BY id DESC LIMIT 200")
        dataset_rows = cursor.fetchall()

        dataset_properties = []

        for row in dataset_rows:
            dataset_id = int(row["id"])

            # skip original dataset rows that already have an override
            if dataset_id in override_ids:
                continue

            dataset_properties.append({
                "id": dataset_id,  # FIXED: use id, not listing_id
                "property_name": f"Dataset Property {dataset_id}",
                "neighbourhood": row.get("neighbourhood") or "Unknown",
                "room_type": row.get("room_type") or "Unknown",
                "price": float(row["price"]) if row.get("price") is not None else 0,
                "minimum_nights": int(row["minimum_nights"]) if row.get("minimum_nights") is not None else 1,
                "availability_365": int(row["availability_365"]) if row.get("availability_365") is not None else 0,
                "description": "Imported from dataset",
                "image_url": "",
                "owner_name": row.get("host_name") or "Unknown",
                "owner_email": "",
                "original_listing_id": dataset_id,
                "source": "Dataset"
            })

        all_properties = admin_properties + dataset_properties

        conn.close()
        return jsonify(all_properties)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/favorites', methods=['GET'])
def get_favorites():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT listing_id FROM favorite_listings")
        results = cursor.fetchall()
        conn.close()

        favorites = [int(row["listing_id"]) for row in results]
        return jsonify(favorites)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/favorites/<int:listing_id>', methods=['POST'])
def add_favorite(listing_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO favorite_listings (listing_id)
        SELECT %s
        WHERE NOT EXISTS (
            SELECT 1 FROM favorite_listings WHERE listing_id = %s
        )
        """
        cursor.execute(query, (listing_id, listing_id))
        conn.commit()
        conn.close()

        return jsonify({"message": "Favorite added successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/favorites/<int:listing_id>', methods=['DELETE'])
def remove_favorite(listing_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM favorite_listings WHERE listing_id = %s", (listing_id,))
        conn.commit()
        conn.close()

        return jsonify({"message": "Favorite removed successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)