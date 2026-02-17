# db/database.py - חיבור ויצירת מסד נתונים
"""מחלקה לניהול חיבור למסד הנתונים"""

import sqlite3
from typing import Optional


class Database:
    """מחלקה לניהול חיבור למסד נתונים SQLite"""

    def __init__(self, db_name: str = "library.db"):
        """
        אתחול חיבור למסד הנתונים

        :param db_name: שם קובץ מסד הנתונים
        """
        self.db_name = db_name
        self.connection: Optional[sqlite3.Connection] = None
        self.cursor: Optional[sqlite3.Cursor] = None
        self.connect()
        self.create_tables()

    def connect(self) -> None:
        """יצירת חיבור למסד הנתונים"""
        self.connection = sqlite3.connect(self.db_name)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
        self.cursor.execute("PRAGMA foreign_keys = ON")

    def close(self) -> None:
        """סגירת החיבור למסד הנתונים"""
        if self.connection:
            self.connection.close()

    def commit(self) -> None:
        """שמירת שינויים"""
        if self.connection:
            self.connection.commit()

    def create_tables(self) -> None:
        """יצירת הטבלאות במסד הנתונים"""
        # טבלת ספרים
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                isbn TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                genre TEXT,
                publication_year INTEGER,
                status TEXT DEFAULT 'available',
                added_date TEXT
            )
        ''')

        # טבלת חברים
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS members (
                member_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                join_date TEXT,
                debt REAL DEFAULT 0.0,
                is_active INTEGER DEFAULT 1
            )
        ''')

        # הוספת עמודות אם לא קיימות (למסדי נתונים קיימים)
        try:
            self.cursor.execute('ALTER TABLE members ADD COLUMN debt REAL DEFAULT 0.0')
        except sqlite3.OperationalError:
            pass  # העמודה כבר קיימת

        try:
            self.cursor.execute('ALTER TABLE members ADD COLUMN is_active INTEGER DEFAULT 1')
        except sqlite3.OperationalError:
            pass  # העמודה כבר קיימת

        # טבלת השאלות עם Foreign Keys
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS loans (
                loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_isbn TEXT,
                member_id INTEGER,
                loan_date TEXT,
                return_date TEXT,
                actual_return_date TEXT,
                status TEXT DEFAULT 'active',
                FOREIGN KEY (book_isbn) REFERENCES books(isbn),
                FOREIGN KEY (member_id) REFERENCES members(member_id)
            )
        ''')

        # טבלת משתמשים
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                full_name TEXT,
                created_at TEXT,
                is_admin INTEGER DEFAULT 0
            )
        ''')

        # טבלת לוג מערכת
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_log (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                user_id INTEGER,
                username TEXT,
                action TEXT NOT NULL,
                details TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')

        self.commit()
        self._create_default_admin()

    def _create_default_admin(self) -> None:
        """יצירת משתמש מנהל ברירת מחדל אם לא קיים"""
        from models import User
        from datetime import datetime

        # בדיקה אם יש משתמשים
        self.cursor.execute('SELECT COUNT(*) FROM users')
        if self.cursor.fetchone()[0] == 0:
            # יצירת מנהל ברירת מחדל
            password_hash, _ = User.hash_password("admin123")
            self.cursor.execute('''
                INSERT INTO users (username, password_hash, email, full_name, created_at, is_admin)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', ("admin", password_hash, "admin@library.com", "מנהל המערכת",
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 1))
            self.commit()
