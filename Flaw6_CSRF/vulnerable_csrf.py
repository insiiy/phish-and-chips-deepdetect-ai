from flask import Flask, request, session, jsonify
import secrets

# Initialize Flask application
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# Session cookie configuration
app.config["SESSION_COOKIE_NAME"] = "vulnerable_session"
app.config["SESSION_COOKIE_SAMESITE"] = None

# Initial watermark setting
watermark_enabled = True


# Simulate an administrator login for local testing
@app.route("/demo/login", methods=["POST"])
def login():
    session.clear()
    session["role"] = "admin"

    return jsonify({
        "message": "Admin login successful."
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

    # Receive the new watermark setting
    value = request.form.get("watermark_enabled")

    if value not in ("true", "false"):
        return jsonify({"error": "Invalid setting"}), 400

    # Vulnerable: update settings without CSRF validation
    watermark_enabled = value == "true"

    return jsonify({
        "message": "Watermark settings updated.",
        "watermark_enabled": watermark_enabled
    })


# Run the vulnerable application locally
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=False)