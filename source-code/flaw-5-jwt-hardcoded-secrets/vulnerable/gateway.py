"""
DeepDetect AI - API Gateway Router (VULNERABLE VERSION)
Flaw 5: Broken JWT Verification & Hardcoded Secrets

DO NOT DEPLOY. This file is intentionally insecure for the demo.
Run:  python gateway.py   ->  http://127.0.0.1:5000
"""
import datetime
import jwt
from flask import Flask, request, jsonify

from config.jwt_secrets import SECRET_KEY   # FLAW A: secret comes from source code

app = Flask(__name__)

# Demo accounts (stand-in for the real user database)
USERS = {
    "analyst": {"password": "analyst123", "role": "user"},
    "admin":   {"password": "Adm1n!2026", "role": "admin"},
}


@app.post("/login")
def login():
    data = request.get_json(force=True)
    user = USERS.get(data.get("username"))
    if not user or user["password"] != data.get("password"):
        return jsonify(error="invalid credentials"), 401

    payload = {
        "sub": data["username"],
        "role": user["role"],
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=15),
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return jsonify(token=token)


def get_claims():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth[7:]

    # FLAW B: the gateway trusts the "alg" value chosen by the client.
    header = jwt.get_unverified_header(token)
    if header.get("alg", "").lower() == "none":
        # Unsigned token -> claims accepted without any signature check
        return jwt.decode(token, options={"verify_signature": False})

    return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])


@app.get("/api/v1/profile")
def profile():
    try:
        claims = get_claims()
    except jwt.PyJWTError as e:
        return jsonify(error=str(e)), 401
    if not claims:
        return jsonify(error="missing token"), 401
    return jsonify(message=f"Hello {claims.get('sub')}", role=claims.get("role"))


@app.get("/api/v1/admin/models")
def admin_models():
    try:
        claims = get_claims()
    except jwt.PyJWTError as e:
        return jsonify(error=str(e)), 401
    if not claims:
        return jsonify(error="missing token"), 401
    if claims.get("role") != "admin":
        return jsonify(error="admin only"), 403
    return jsonify(
        message="ADMIN ACCESS GRANTED",
        data=["detector_v3.pt", "watermark_policy.json", "executive_threat_reports/"],
    )


if __name__ == "__main__":
    app.run(port=5000)
