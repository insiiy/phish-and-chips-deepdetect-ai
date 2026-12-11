import sqlite3
from database import DB_PATH

# Connect to the SQLite database
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Get the media title from the user
title = input("Enter media title: ")

# Vulnerable: construct SQL query using string concatenation
query = "SELECT * FROM media WHERE title = '" + title + "'"

# Display the constructed SQL query
print("\nSQL query:", query)

# Execute the query and retrieve all matching records
cursor.execute(query)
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