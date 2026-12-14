"""SQLite storage. Every query uses ? placeholders, never string formatting (lesson 4)."""
import os
import sqlite3

DB_PATH = os.getenv("DB_PATH", "grades.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('student', 'teacher', 'admin'))
            );
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL REFERENCES users(id),
                subject TEXT NOT NULL,
                score REAL NOT NULL,
                teacher_id INTEGER NOT NULL REFERENCES users(id)
            );
            """
        )
