# Flaw 6: CSRF on Watermark & Policy Settings

## 1. Overview

This implementation demonstrates the Cross-Site Request
Forgery (CSRF) vulnerability in the watermark settings
function of DeepDetect AI.

The vulnerability occurs when the application relies on
administrator session cookies without validating an
Anti-CSRF token before processing sensitive requests.

This may result in unintended modification of watermark
settings without the administrator's consent.

## 2. Vulnerability Details

- Vulnerability: Cross-Site Request Forgery (CSRF)
- Endpoint: POST /api/v1/settings/watermark
- OWASP Category: Broken Access Control
- STRIDE Category: Tampering
- Root Cause: Missing CSRF token validation and
  insufficient SameSite cookie protection.

## 3. Technologies Used

- Python
- Flask
- HTML
- Visual Studio Code
- Postman
- Google Chrome

## 4. Folder Structure

- vulnerable/ - Vulnerable implementation materials.
- fixed/ - Secure implementation.
- tests/ - Security testing files and evidence.
- tests/browser_test/ - Local HTML testing materials.
- tests/screenshots/ - Postman and browser testing evidence.

Vulnerable executable code and local browser testing
materials are shared privately for educational assessment.

## 5. Installation

Install Flask:

```bash
pip install flask
```

Open a terminal in the flaw-6-csrf folder.

## 6. Running the Secure Implementation

Run the secure API:

```bash
python fixed/secure_csrf.py
```

The secure API runs on:

http://127.0.0.1:5003

The API endpoints are:

- POST /demo/login
- GET /api/v1/settings/watermark
- POST /api/v1/settings/watermark

The login endpoint simulates an administrator session
for educational testing.

The watermark setting is initially enabled and is reset
when the server is restarted.

## 7. Security Improvements

### Anti-CSRF Token Generation

A random CSRF token is generated when an administrator
logs into the application.

The token is stored in the administrator's session.

### Anti-CSRF Token Validation

The application compares the submitted token with the
token stored in the administrator's session.

Requests containing missing or invalid tokens are
rejected with a 403 Forbidden response.

### SameSite Cookie Protection

The session cookie is configured with SameSite=Strict
to restrict cookie transmission in cross-site requests.

The HttpOnly attribute is also enabled to prevent
JavaScript from directly accessing the session cookie.

## 8. API Testing Results

| Test Case | HTTP Status | Watermark Status |
|---|---|---|
| Vulnerable API - Missing Token | 200 OK | Disabled |
| Secure API - Missing Token | 403 Forbidden | Remains Enabled |
| Secure API - Invalid Token | 403 Forbidden | Remains Enabled |
| Secure API - Valid Token | 200 OK | Disabled |

The secure implementation rejects requests containing
missing or invalid CSRF tokens while maintaining the
original functionality for legitimate requests.

## 9. Browser-Based Security Testing

Browser-based testing evaluates CSRF token validation
and SameSite cookie behaviour.

The vulnerable implementation accepts the tested
same-site, cross-origin request without a CSRF token.

The secure implementation rejects requests without
a valid CSRF token.

Additional cross-site GET testing evaluates whether
the browser includes the administrator session cookie.

The SameSite=Strict attribute provides an additional
layer of protection against cross-site requests.

Testing evidence is available in the tests folder.

## 10. Conclusion

The implementation of Anti-CSRF token validation
and SameSite cookie protection reduces the risk of
unauthorized configuration changes.

These security improvements help maintain the
integrity of the DeepDetect AI platform.

## 11. References

- [OWASP CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [OWASP Top 10 - Broken Access Control](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/)
- [MDN Web Docs - Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## 12. Disclaimer

This project is developed for educational purposes
as part of the TTTN3133 Secure Programming course.

All security testing is performed in a controlled
local environment using simulated administrator
sessions and sample configurations.

The prototype is not intended for production use.
