# models/user.py - מחלקת משתמש
"""מחלקה המייצגת משתמש במערכת"""

import hashlib
import secrets
from datetime import datetime


class User:
    """מחלקה המייצגת משתמש במערכת"""

    def __init__(self, username: str, password_hash: str = None,
                 email: str = "", full_name: str = "",
                 user_id: int = None, created_at: str = None,
                 is_admin: bool = False):
        """
        אתחול אובייקט משתמש

        :param username: שם משתמש
        :param password_hash: סיסמה מוצפנת
        :param email: כתובת אימייל
        :param full_name: שם מלא
        :param user_id: מזהה ייחודי
        :param created_at: תאריך יצירה
        :param is_admin: האם מנהל
        """
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.email = email
        self.full_name = full_name
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.is_admin = is_admin

    def __str__(self) -> str:
        return f"{self.full_name} ({self.username})"

    def __repr__(self) -> str:
        return f"User(id={self.user_id}, username='{self.username}')"

    @staticmethod
    def hash_password(password: str, salt: str = None) -> tuple:
        """
        הצפנת סיסמה

        :param password: סיסמה גולמית
        :param salt: מלח (אם לא מסופק יווצר חדש)
        :return: tuple של (hash, salt)
        """
        if salt is None:
            salt = secrets.token_hex(16)

        # SHA-256 עם מלח
        salted = f"{salt}{password}".encode('utf-8')
        password_hash = hashlib.sha256(salted).hexdigest()

        return f"{salt}${password_hash}", salt

    def verify_password(self, password: str) -> bool:
        """
        אימות סיסמה

        :param password: סיסמה לבדיקה
        :return: True אם הסיסמה נכונה
        """
        if not self.password_hash or '$' not in self.password_hash:
            return False

        salt = self.password_hash.split('$')[0]
        computed_hash, _ = User.hash_password(password, salt)

        return computed_hash == self.password_hash

    def to_dict(self) -> dict:
        """המרה למילון"""
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'created_at': self.created_at,
            'is_admin': self.is_admin
        }

    @classmethod
    def from_row(cls, row) -> 'User':
        """יצירת אובייקט משורת מסד נתונים"""
        return cls(
            user_id=row['user_id'],
            username=row['username'],
            password_hash=row['password_hash'],
            email=row['email'],
            full_name=row['full_name'],
            created_at=row['created_at'],
            is_admin=bool(row['is_admin'])
        )
