
# Flaw 2: Broken Object Level Authorization (BOLA/IDOR)

## 1. Vulnerability Overview

DeepDetect AI contains a BOLA/IDOR vulnerability in the API endpoint:

`GET /api/v1/forensics/report/{id}`

The application does not properly verify whether the authenticated user owns or has permission to access the requested forensic report.

## 2. How the Vulnerability Occurs

An authenticated user may change the report ID in the API request and attempt to access another user's report.

For example:
- User A accesses report ID 101.
- User A changes the report ID to 102.
- If report 102 belongs to User B and the server does not check ownership, User A may access User B's report.

## 3. Security Impact

- Unauthorized access to forensic reports.
- Exposure of confidential investigation results.
- Privacy violations.
- Loss of user trust.

## 4. Proposed Solution

Implement server-side authorization checks for every report request. The system must verify that the authenticated user owns the report or has an explicitly assigned permission to access it.
