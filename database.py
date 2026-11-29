import sqlite3
from datetime import datetime, timezone

DATABASE = "chat.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)


def save_message(username, message):
    timestamp = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO messages (username, message, timestamp)
            VALUES (?, ?, ?)
            """,
            (username, message, timestamp)
        )


def get_messages():
    with get_connection() as connection:
        messages = connection.execute(
            """
            SELECT username, message, timestamp
            FROM messages
            ORDER BY id ASC
            """
        ).fetchall()

    return [dict(message) for message in messages]