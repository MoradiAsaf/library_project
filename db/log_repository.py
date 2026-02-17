# db/log_repository.py - מאגר לוגים
"""מחלקה לניהול לוג המערכת"""

import sqlite3
from datetime import datetime
from typing import List, Optional
from db.database import Database


class LogEntry:
    """רשומת לוג"""

    def __init__(self, action: str, details: str = "",
                 user_id: int = None, username: str = None,
                 log_id: int = None, timestamp: str = None):
        self.log_id = log_id
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.user_id = user_id
        self.username = username or "אורח"
        self.action = action
        self.details = details

    @classmethod
    def from_row(cls, row) -> 'LogEntry':
        return cls(
            log_id=row['log_id'],
            timestamp=row['timestamp'],
            user_id=row['user_id'],
            username=row['username'],
            action=row['action'],
            details=row['details']
        )


class LogRepository:
    """מאגר לניהול לוג המערכת"""

    # סוגי פעולות
    ACTION_LOGIN = "התחברות"
    ACTION_LOGOUT = "התנתקות"
    ACTION_REGISTER = "הרשמה"
    ACTION_ADD_BOOK = "הוספת ספר"
    ACTION_EDIT_BOOK = "עריכת ספר"
    ACTION_DELETE_BOOK = "מחיקת ספר"
    ACTION_ADD_MEMBER = "הוספת חבר"
    ACTION_EDIT_MEMBER = "עריכת חבר"
    ACTION_DELETE_MEMBER = "מחיקת חבר"
    ACTION_NEW_LOAN = "השאלה חדשה"
    ACTION_RETURN_BOOK = "החזרת ספר"
    ACTION_PAY_DEBT = "תשלום חוב"
    ACTION_BACKUP = "גיבוי מסד נתונים"
    ACTION_RESTORE = "שחזור מסד נתונים"
    ACTION_EXPORT = "ייצוא נתונים"

    def __init__(self, db: Database):
        """
        אתחול המאגר

        :param db: אובייקט מסד נתונים
        """
        self.db = db

    def log(self, action: str, details: str = "",
            user_id: int = None, username: str = None) -> bool:
        """
        רישום פעולה בלוג

        :param action: סוג הפעולה
        :param details: פרטים נוספים
        :param user_id: מזהה משתמש
        :param username: שם משתמש
        :return: True אם הרישום הצליח
        """
        try:
            self.db.cursor.execute('''
                INSERT INTO system_log (timestamp, user_id, username, action, details)
                VALUES (?, ?, ?, ?, ?)
            ''', (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                  user_id, username or "אורח", action, details))
            self.db.commit()
            return True
        except sqlite3.Error:
            return False

    def get_all(self, limit: int = 100) -> List[LogEntry]:
        """שליפת כל הלוגים"""
        self.db.cursor.execute('''
            SELECT * FROM system_log
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        return [LogEntry.from_row(row) for row in self.db.cursor.fetchall()]

    def get_by_user(self, user_id: int, limit: int = 50) -> List[LogEntry]:
        """שליפת לוגים של משתמש מסוים"""
        self.db.cursor.execute('''
            SELECT * FROM system_log
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (user_id, limit))
        return [LogEntry.from_row(row) for row in self.db.cursor.fetchall()]

    def get_by_action(self, action: str, limit: int = 50) -> List[LogEntry]:
        """שליפת לוגים לפי סוג פעולה"""
        self.db.cursor.execute('''
            SELECT * FROM system_log
            WHERE action = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (action, limit))
        return [LogEntry.from_row(row) for row in self.db.cursor.fetchall()]

    def get_by_date_range(self, start_date: str, end_date: str) -> List[LogEntry]:
        """שליפת לוגים בטווח תאריכים"""
        self.db.cursor.execute('''
            SELECT * FROM system_log
            WHERE date(timestamp) BETWEEN ? AND ?
            ORDER BY timestamp DESC
        ''', (start_date, end_date))
        return [LogEntry.from_row(row) for row in self.db.cursor.fetchall()]

    def clear_old_logs(self, days: int = 90) -> int:
        """מחיקת לוגים ישנים"""
        try:
            self.db.cursor.execute('''
                DELETE FROM system_log
                WHERE date(timestamp) < date('now', ?)
            ''', (f'-{days} days',))
            self.db.commit()
            return self.db.cursor.rowcount
        except sqlite3.Error:
            return 0

    def get_statistics(self) -> dict:
        """סטטיסטיקות לוג"""
        stats = {}

        # סה"כ רשומות
        self.db.cursor.execute('SELECT COUNT(*) FROM system_log')
        stats['total_entries'] = self.db.cursor.fetchone()[0]

        # פעולות היום
        self.db.cursor.execute('''
            SELECT COUNT(*) FROM system_log
            WHERE date(timestamp) = date('now')
        ''')
        stats['today_entries'] = self.db.cursor.fetchone()[0]

        # פעולות נפוצות
        self.db.cursor.execute('''
            SELECT action, COUNT(*) as count
            FROM system_log
            GROUP BY action
            ORDER BY count DESC
            LIMIT 5
        ''')
        stats['top_actions'] = self.db.cursor.fetchall()

        return stats
