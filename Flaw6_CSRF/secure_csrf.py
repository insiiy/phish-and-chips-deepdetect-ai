from flask import Flask, request, session, jsonify
import secrets

# Initialize Flask application
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# Secure session cookie configuration
app.config["SESSION_COOKIE_NAME"] = "secure_session"
app.config["SESSION_COOKIE_SAMESITE"] = "Strict"
app.config["SESSION_COOKIE_HTTPONLY"] = True

# Initial watermark setting
watermark_enabled = True


# Simulate an administrator login for local testing
@app.route("/demo/login", methods=["POST"])
def login():
    session.clear()
    session["role"] = "admin"

    # Generate a unique CSRF token for the session
    session["csrf_token"] = secrets.token_hex(32)

    return jsonify({
        "message": "Admin login successful.",
        "csrf_token": session["csrf_token"]
    })


# Retrieve the current watermark setting
@app.route("/api/v1/settings/watermark", methods=["GET"])
def get_watermark():

    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401

    return jsonify({
        "watermark_enabled": watermark_enabled
    })


# Update the watermark setting
@app.route("/api/v1/settings/watermark", methods=["POST"])
def update_watermark():
    global watermark_enabled

    # Check administrator session
    if session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401

    # Retrieve the submitted and stored CSRF tokens
    submitted_token = request.form.get("csrf_token", "")
    stored_token = session.get("csrf_token", "")

    # Secure: validate the CSRF token
    if not submitted_token or not stored_token or not secrets.compare_digest(
        submitted_token.encode(), stored_token.encode()
    ):
        return jsonify({
            "error": "Invalid or missing CSRF token.",
            "watermark_enabled": watermark_enabled
        }), 403

    # Receive and validate the new watermark setting
    value = request.form.get("watermark_enabled")

    if value not in ("true", "false"):
        return jsonify({"error": "Invalid setting"}), 400

    # Update settings only after successful validation
    watermark_enabled = value == "true"

    return jsonify({
        "message": "Watermark settings updated.",
        "watermark_enabled": watermark_enabled
    })


# Run the secure application locally
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003, debug=False)