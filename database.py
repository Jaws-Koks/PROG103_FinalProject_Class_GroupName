"""
database.py
------------
Handles all SQLite database operations for the Household Waste
Collection Tracker.

This module is responsible ONLY for talking to the database.
It does not know about the GUI and does not know about business
rules (e.g. what counts as "overdue"). Those decisions live in
logic.py. Keeping this separation is part of the structured
programming requirement: GUI -> logic -> database, each layer
doing one job.
"""

import sqlite3
import hashlib
import os

# ---------------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------------
DB_FOLDER = os.path.join(os.path.dirname(__file__), "data")
DB_PATH = os.path.join(DB_FOLDER, "waste_tracker.db")


# ---------------------------------------------------------------
# CONNECTION HELPER
# ---------------------------------------------------------------
def get_connection():
    """
    Create and return a new SQLite connection.
    A fresh connection is opened per call instead of keeping one
    global connection alive. This keeps the function simple and
    avoids threading issues with tkinter's event loop.
    """
    os.makedirs(DB_FOLDER, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row  # lets us access columns by name
    return connection


# ---------------------------------------------------------------
# SCHEMA CREATION
# ---------------------------------------------------------------
def initialize_database():
    """
    Creates the 'users' and 'records' tables if they do not already
    exist. Safe to call every time the app starts.
    """
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            security_answer_hash TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            gender TEXT NOT NULL,
            zone TEXT NOT NULL,
            contact TEXT,
            waste_type TEXT NOT NULL,
            weight_kg REAL NOT NULL,
            status TEXT NOT NULL,
            created_date TEXT NOT NULL,
            last_collection_date TEXT
        )
    """)

    connection.commit()
    connection.close()


# ---------------------------------------------------------------
# PASSWORD HASHING (basic security, no extra dependency needed)
# ---------------------------------------------------------------
def hash_text(plain_text):
    """
    Returns a SHA-256 hash of the given text.
    Used for both passwords and the security-question answer so
    that nothing sensitive is stored as plain text in the database.
    """
    return hashlib.sha256(plain_text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------
# USER (AUTH) FUNCTIONS
# ---------------------------------------------------------------
def create_user(username, password, security_answer=""):
    """
    Inserts a new user record. Returns True on success,
    False if the username already exists.
    """
    connection = get_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, security_answer_hash) "
            "VALUES (?, ?, ?)",
            (username, hash_text(password), hash_text(security_answer.lower().strip()))
        )
        connection.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        connection.close()


def get_user_by_username(username):
    """Returns the user row (or None) matching the given username."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    connection.close()
    return user


def update_user_password(username, new_password):
    """Updates a user's password hash. Used by 'Forgot Password'."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (hash_text(new_password), username)
    )
    connection.commit()
    affected = cursor.rowcount
    connection.close()
    return affected > 0


# ---------------------------------------------------------------
# RECORD (HOUSEHOLD / COLLECTION) FUNCTIONS
# ---------------------------------------------------------------
def insert_record(record):
    """
    Inserts one household/collection record.
    'record' is expected to be a tuple matching the column order:
    (full_name, gender, zone, contact, waste_type, weight_kg,
     status, created_date, last_collection_date)
    """
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO records
        (full_name, gender, zone, contact, waste_type, weight_kg,
         status, created_date, last_collection_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, record)
    connection.commit()
    connection.close()


def fetch_all_records():
    """Returns every record in the database as a list of sqlite3.Row."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM records ORDER BY id")
    rows = cursor.fetchall()
    connection.close()
    return rows


def count_records():
    """Returns how many records currently exist."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) AS total FROM records")
    total = cursor.fetchone()["total"]
    connection.close()
    return total


def delete_all_records():
    """Removes all records. Useful for resetting sample data."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM records")
    connection.commit()
    connection.close()
