# Flaw 3: Dynamic SQL Injection in Forensics Search

## 1. Overview

This implementation demonstrates the SQL Injection vulnerability
in the media search function of DeepDetect AI.

The vulnerability occurs when user input is directly combined
with an SQL query through string concatenation, allowing
unintended data retrieval.

## 2. Vulnerability Details

- Vulnerability: SQL Injection
- Endpoint: POST /api/v1/media/search
- OWASP Category: Injection
- STRIDE Category: Information Disclosure

## 3. Technologies Used

- Python
- Flask
- SQLite
- Visual Studio Code
- Postman

## 4. Folder Structure

- `database.py` - SQLite database initialization and sample data.
- `vulnerable/` - Vulnerable implementation materials.
- `fixed/` - Secure implementation using parameterized queries.
- `tests/` - Security testing evidence.

## 5. Installation

Install Flask:

```bash
pip install flask
```

Open a terminal in the flaw-3-sql-injection folder.

Initialize the database:

```bash
python database.py
```

## 6. Running the Secure Implementation

From the flaw-3-sql-injection folder, run:

```bash
python fixed/secure_api.py
```

The secure API runs on port 5001.

API endpoint:

http://127.0.0.1:5001/api/v1/media/search

Use Postman to submit a normal POST request with a JSON body:

```json
{
    "title": "Interview Video"
}
```

## 7. Security Improvement

Parameterized queries are implemented to separate user
input from SQL statements.

The user input is treated as data rather than executable
SQL instructions, preventing the demonstrated SQL Injection
vulnerability.

## 8. Testing Results

| Test Case | Vulnerable API | Secure API |
|---|---|---|
| Normal search input | 1 record | 1 record |
| SQL Injection test | 4 records | 0 records |

The secure implementation prevents unintended data
retrieval while maintaining the original search functionality.

Testing evidence is available in the tests folder.

## 9. References

- [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- [OWASP Top 10 - Injection](https://top10.owasp.org/2025/A05_2025-Injection/)
- [Python SQLite3 Documentation](https://docs.python.org/3/library/sqlite3.html)

## 10. Disclaimer

This project is developed for educational purposes as part
of the TTTN3133 Secure Programming course.

All security testing is conducted in a controlled local
environment using sample data.
