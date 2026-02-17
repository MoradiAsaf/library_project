# db/user_repository.py - מאגר משתמשים
"""מחלקה לניהול פעולות על משתמשים"""

import sqlite3
from typing import List, Optional
from models import User
from db.database import Database


class UserRepository:
    """מאגר לניהול משתמשים במסד הנתונים"""

    def __init__(self, db: Database):
        """
        אתחול המאגר

        :param db: אובייקט מסד נתונים
        """
        self.db = db

    def add(self, user: User) -> Optional[int]:
        """
        הוספת משתמש חדש

        :param user: אובייקט משתמש להוספה
        :return: מזהה המשתמש החדש או None
        """
        try:
            self.db.cursor.execute('''
                INSERT INTO users (username, password_hash, email, full_name, created_at, is_admin)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user.username, user.password_hash, user.email,
                  user.full_name, user.created_at, int(user.is_admin)))
            self.db.commit()
            return self.db.cursor.lastrowid
        except sqlite3.IntegrityError:
            return None

    def get(self, user_id: int) -> Optional[User]:
        """שליפת משתמש לפי מזהה"""
        self.db.cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        row = self.db.cursor.fetchone()
        return User.from_row(row) if row else None

    def get_by_username(self, username: str) -> Optional[User]:
        """שליפת משתמש לפי שם משתמש"""
        self.db.cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        row = self.db.cursor.fetchone()
        return User.from_row(row) if row else None

    def get_all(self) -> List[User]:
        """שליפת כל המשתמשים"""
        self.db.cursor.execute('SELECT * FROM users ORDER BY username')
        return [User.from_row(row) for row in self.db.cursor.fetchall()]

    def authenticate(self, username: str, password: str) -> Optional[User]:
        """
        אימות משתמש

        :param username: שם משתמש
        :param password: סיסמה
        :return: אובייקט משתמש אם האימות הצליח, אחרת None
        """
        user = self.get_by_username(username)
        if user and user.verify_password(password):
            return user
        return None

    def update(self, user: User) -> bool:
        """עדכון פרטי משתמש"""
        try:
            self.db.cursor.execute('''
                UPDATE users
                SET email = ?, full_name = ?
                WHERE user_id = ?
            ''', (user.email, user.full_name, user.user_id))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def change_password(self, user_id: int, new_password: str) -> bool:
        """שינוי סיסמה"""
        try:
            password_hash, _ = User.hash_password(new_password)
            self.db.cursor.execute('''
                UPDATE users
                SET password_hash = ?
                WHERE user_id = ?
            ''', (password_hash, user_id))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def delete(self, user_id: int) -> bool:
        """מחיקת משתמש"""
        try:
            self.db.cursor.execute('DELETE FROM users WHERE user_id = ?', (user_id,))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def username_exists(self, username: str) -> bool:
        """בדיקה אם שם משתמש קיים"""
        self.db.cursor.execute('SELECT 1 FROM users WHERE username = ?', (username,))
        return self.db.cursor.fetchone() is not None
