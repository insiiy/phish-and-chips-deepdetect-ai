# Flaw 2: BOLA/IDOR Test Cases

| Test | Expected Result |
|---|---|
| User accesses their own report | HTTP 200 OK |
| User accesses another user's report | HTTP 403 Forbidden |
| Unauthenticated user requests a report | HTTP 401 Unauthorized |
| User requests a non-existent report | HTTP 404 Not Found |
| Authorized investigator accesses an assigned report | HTTP 200 OK |

## Testing Objective

To verify that users can only access forensic reports they own or have been explicitly authorized to access.
