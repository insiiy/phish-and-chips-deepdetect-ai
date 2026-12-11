import sqlite3
from database import DB_PATH

# Connect to the SQLite database
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Get the media title from the user
title = input("Enter media title: ")

# Secure: use a parameterized query with a placeholder
query = "SELECT * FROM media WHERE title = ?"

# Display the SQL query
print("\nSQL query:", query)

# Bind user input separately to prevent SQL injection
cursor.execute(query, (title,))

# Retrieve all matching records
rows = cursor.fetchall()

# Display the total number of records returned
print("\nTotal records:", len(rows))

# Display each matching media record
for row in rows:
    print(row)

# Display a message if no records are found
if not rows:
    print("No matching media found.")

# Close the database connection
conn.close()