# Flaw 5 – Broken JWT Verification & Hardcoded Secrets

Case Study 8: DeepDetect AI — TTTN3133 Secure Programming
Group: PHISH & CHIPS · Member: Ahli 4 (API & Crypto Specialist)

## Overview
The API Gateway authenticates requests using JSON Web Tokens (JWT). Two weaknesses
make it exploitable:

1. **Hardcoded secret** — the HMAC signing key is written directly in
   `config/jwt_secrets.py`, so anyone who reads the source can forge valid tokens.
2. **Broken verification** — the gateway accepts tokens signed with the `none`
   algorithm, so an unsigned token claiming `role: admin` is accepted without any
   signature check.

Together these allow authentication bypass and privilege escalation.

## Folder structure
```
flaw-5-jwt-hardcoded-secrets/
├── vulnerable/
│   ├── gateway.py          # insecure gateway (accepts alg=none)
│   └── config/
│       └── jwt_secrets.py  # hardcoded secret key
├── fixed/
│   └── gateway.py          # secure gateway (HS256 only, env secret, expiry)
├── tests/
│   └── test_flaw5.py       # verifies valid/tampered/none/expired tokens
└── requirements.txt
```

## Setup
```bash
pip install -r requirements.txt
```

## Run the vulnerable gateway
```bash
cd vulnerable
python gateway.py          # http://127.0.0.1:5000
```
A forged token with `alg=none` and `role=admin` is accepted at
`GET /api/v1/admin/models` → returns "ADMIN ACCESS GRANTED".

## Run the fixed gateway
```bash
# PowerShell: generate and set a new secret
$env:JWT_SECRET_KEY = (python -c "import secrets; print(secrets.token_urlsafe(32))")
cd fixed
python gateway.py          # http://127.0.0.1:5001
```
The same forged token is now rejected with `401 invalid token`.

## Run the tests
```bash
python tests/test_flaw5.py
```
Expected result:

|                Test              |  Vulnerable  |  Fixed   |
|----------------------------------|--------------|----------|
| Valid signed token               |   Accepted   | Accepted |
| Tampered signature               |   Rejected   | Rejected |
| Unsigned token (alg=none, admin) | **Accepted** | Rejected |
| Expired token                    |   Rejected   | Rejected |

## Mitigation summary
- Secret loaded from the `JWT_SECRET_KEY` environment variable (not source code).
- The exposed key is treated as compromised; a new key is generated and the old one retired.
- Only `HS256` is accepted — the `none` algorithm is rejected.
- Signature and expiry are verified before any claim is trusted.

The vulnerable code is intentionally insecure for demonstration only
