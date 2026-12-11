"""
Flaw 5 - Test / evidence harness (no server needed).

It builds four tokens and checks how each gateway handles them:
  1. Valid signed token
  2. Token with a tampered signature
  3. Unsigned token (alg = none) forging role=admin
  4. Expired token

The VULNERABLE verifier accepts the none-token (proof the flaw exists).
The SECURE verifier rejects everything except the valid token.

Run:  python test_flaw5.py
"""
import base64
import datetime
import json

import jwt

VULN_SECRET = "deepdetect_secret_key_2026"   # the hardcoded key, for the demo only
SECURE_SECRET = "a" * 40                      # stand-in for the env-var secret in a test


def now_plus(minutes):
    return datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=minutes)


def b64(obj):
    return base64.urlsafe_b64encode(json.dumps(obj).encode()).rstrip(b"=").decode()


# ---- the two verifiers under test ----------------------------------------
def vulnerable_verify(token):
    # trusts the client's alg; accepts unsigned tokens
    if jwt.get_unverified_header(token).get("alg", "").lower() == "none":
        return jwt.decode(token, options={"verify_signature": False})
    return jwt.decode(token, VULN_SECRET, algorithms=["HS256"])


def secure_verify(token):
    # server fixes the algorithm, requires claims, checks expiry
    return jwt.decode(
        token, SECURE_SECRET,
        algorithms=["HS256"],
        options={"require": ["exp", "sub", "role"]},
    )


# ---- build the four test tokens for a given server secret ----------------
def build_cases(secret):
    valid = jwt.encode({"sub": "analyst", "role": "user", "exp": now_plus(15)}, secret, algorithm="HS256")

    parts = valid.split(".")
    parts[2] = ("B" if parts[2][0] != "B" else "C") + parts[2][1:]
    tampered = ".".join(parts)

    none_forged = f"{b64({'alg': 'none', 'typ': 'JWT'})}.{b64({'sub': 'attacker', 'role': 'admin', 'exp': int(now_plus(60).timestamp())})}."

    expired = jwt.encode({"sub": "analyst", "role": "user", "exp": now_plus(-5)}, secret, algorithm="HS256")

    return [
        ("1. Valid signed token", valid),
        ("2. Tampered signature", tampered),
        ("3. Unsigned token, alg=none, role=admin", none_forged),
        ("4. Expired token", expired),
    ]


def run(name, verify, secret):
    print(f"\n================ {name} ================")
    for label, token in build_cases(secret):
        try:
            claims = verify(token)
            print(f"  ACCEPTED  {label:45}  role={claims.get('role')}")
        except jwt.PyJWTError as e:
            print(f"  REJECTED  {label:45}  ({type(e).__name__})")


run("VULNERABLE verifier", vulnerable_verify, VULN_SECRET)
run("SECURE verifier", secure_verify, SECURE_SECRET)

print("\nExpected: the vulnerable verifier ACCEPTS case 3 (the forged admin token).")
print("The secure verifier REJECTS cases 2, 3 and 4, and ACCEPTS only case 1.")
