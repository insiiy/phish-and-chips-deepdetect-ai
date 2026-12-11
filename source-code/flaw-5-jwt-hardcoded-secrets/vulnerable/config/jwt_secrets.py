# VULNERABLE: the HMAC secret key is hardcoded in cleartext in the source code.
# Anyone who can read the repository can copy this key and sign their own tokens.
SECRET_KEY = "deepdetect_secret_key_2026"
