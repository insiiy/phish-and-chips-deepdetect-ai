# Flaw 2: BOLA/IDOR Mitigation Strategies

## 1. Overview

The BOLA/IDOR vulnerability in DeepDetect AI occurs because the application does not properly verify whether a user is authorized to access a requested forensic report.

To prevent unauthorized access, the application must implement proper authorization checks on the server side.

## 2. Recommended Mitigation Strategies

### 2.1 Implement Server-Side Authorization
- Verify the identity of the authenticated user.
- Check whether the requested report belongs to that user.
- Deny access if the user does not have permission.

### 2.2 Apply Role-Based Access Control (RBAC)
- Assign appropriate roles to users, such as Admin, Investigator and Regular User.
- Define which reports each role is allowed to access.
- Ensure users cannot perform actions beyond their assigned permissions.

### 2.3 Follow Complete Mediation
- Verify authorization every time a user requests a forensic report.
- Do not rely on previous authorization checks.
- Apply access control consistently across all report-related API endpoints.

### 2.4 Use Secure API Responses
- Return HTTP 401 when authentication is required but missing or invalid.
- Return HTTP 403 when an authenticated user is not authorized.
- Avoid exposing sensitive report information in error messages.

### 2.5 Perform Security Testing
- Test whether User A can access User B's report.
- Test access using different user roles.
- Verify that unauthorized requests are rejected.

## 3. Expected Security Improvements

After implementing these mitigation strategies:
- Users can only access reports they own or are authorized to view.
- Unauthorized report access is prevented.
- Sensitive forensic information is better protected.
- The application has stronger access control.

## 4. Conclusion

Implementing server-side authorization, RBAC and Complete Mediation helps protect DeepDetect AI against BOLA/IDOR attacks. These measures ensure that every report request is properly checked before access is granted.
