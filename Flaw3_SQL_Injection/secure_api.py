from flask import Flask, request, jsonify
from contextlib import closing
import sqlite3
from database import DB_PATH

# Initialize Flask application
app = Flask(__name__)

# Define the media search API endpoint
@app.route("/api/v1/media/search", methods=["POST"])
def search_media():

    # Receive JSON data from the client
    data = request.get_json(silent=True)

    # Check if a valid media title is provided
    if not isinstance(data, dict) or not isinstance(data.get("title"), str):
        return jsonify({"error": "A media title is required."}), 400

    title = data["title"]

    # Secure: use a parameterized query
    query = "SELECT * FROM media WHERE title = ?"

    # Connect to the database and execute the query
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()

        # Bind user input separately to prevent SQL injection
        cursor.execute(query, (title,))
        rows = cursor.fetchall()

    # Convert database records into dictionaries
    results = [dict(row) for row in rows]

    # Return search results in JSON format
    return jsonify({
        "total_records": len(results),
        "media": results
    })

# Run the secure API on localhost
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)