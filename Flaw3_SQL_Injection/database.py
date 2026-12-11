import sqlite3
from pathlib import Path

# Set the database file location
DB_PATH = Path(__file__).with_name("deepdetect.db")

if __name__ == "__main__":

    # Connect to the SQLite database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create the media table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS media (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    # Sample media records
    records = [
        (1, "Interview Video", "Authentic"),
        (2, "Celebrity Video", "Deepfake"),
        (3, "News Report", "Authentic"),
        (4, "Conference Video", "Pending")
    ]

    # Insert records and avoid duplicate entries
    cursor.executemany(
        "INSERT OR IGNORE INTO media VALUES (?, ?, ?)",
        records
    )

    # Save changes and close the database connection
    conn.commit()
    conn.close()

    # Display successful database setup
    print("Database created successfully.")
    print("Dummy media records are ready.")