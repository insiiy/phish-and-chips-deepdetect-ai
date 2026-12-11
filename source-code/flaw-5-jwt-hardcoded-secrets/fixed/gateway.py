"""
DeepDetect AI - API Gateway Router (SECURE VERSION)
Flaw 5 fixed: no hardcoded secret, strict JWT verification.

Before running, set the secret (PowerShell):
    $env:JWT_SECRET_KEY = (python -c "import secrets; print(secrets.token_urlsafe(32))")
Run:  python gateway.py   ->  http://127.0.0.1:5001
"""
import datetime
import os
from functools import wraps

import jwt
from flask import Flask, request, jsonify, g

# FIX A: secret is loaded from the environment, never written in source code.
SECRET_KEY = os.environ.get("JWT_SECRET_KEY")
if not SECRET_KEY or len(SECRET_KEY) < 32:
    raise RuntimeError("JWT_SECRET_KEY is missing or too short (need 32+ characters)")

# FIX B: the server decides the algorithm. "none" is never allowed.
ALLOWED_ALGORITHMS = ["HS256"]
TOKEN_LIFETIME = datetime.timedelta(minutes=15)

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

    now = datetime.datetime.now(datetime.timezone.utc)
    payload = {"sub": data["username"], "role": user["role"], "iat": now, "exp": now + TOKEN_LIFETIME}
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return jsonify(token=token)


def verify_token(token):
    """Verify signature, algorithm and expiry BEFORE any claim is trusted."""
    return jwt.decode(
        token,
        SECRET_KEY,
        algorithms=ALLOWED_ALGORITHMS,              # rejects alg=none and any other alg
        options={"require": ["exp", "sub", "role"]},  # these claims must exist
    )


def require_jwt(role=None):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            auth = request.headers.get("Authorization", "")
            if not auth.startswith("Bearer "):
                return jsonify(error="missing token"), 401
            try:
                g.claims = verify_token(auth[7:])
            except jwt.ExpiredSignatureError:
                return jsonify(error="token expired"), 401
            except jwt.PyJWTError:
                # Generic message: do not tell the attacker which check failed
                return jsonify(error="invalid token"), 401
            if role and g.claims.get("role") != role:
                return jsonify(error="admin only"), 403
            return view(*args, **kwargs)
        return wrapper
    return decorator


@app.get("/api/v1/profile")
@require_jwt()
def profile():
    return jsonify(message=f"Hello {g.claims['sub']}", role=g.claims["role"])


@app.get("/api/v1/admin/models")
@require_jwt(role="admin")
def admin_models():
    return jsonify(
        message="ADMIN ACCESS GRANTED",
        data=["detector_v3.pt", "watermark_policy.json", "executive_threat_reports/"],
    )


if __name__ == "__main__":
    app.run(port=5001)
