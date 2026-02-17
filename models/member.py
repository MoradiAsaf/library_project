# models/member.py - מחלקת חבר
"""מחלקה המייצגת חבר בספרייה"""

from datetime import datetime


class Member:
    """מחלקה המייצגת חבר בספרייה"""

    def __init__(self, name: str, email: str, phone: str = "",
                 member_id: int = None, join_date: str = None, debt: float = 0.0,
                 is_active: bool = True):
        """
        אתחול אובייקט חבר

        :param name: שם מלא
        :param email: כתובת אימייל
        :param phone: מספר טלפון
        :param member_id: מזהה ייחודי (נוצר אוטומטית)
        :param join_date: תאריך הצטרפות
        :param debt: סכום חוב (קנסות)
        :param is_active: האם החבר פעיל
        """
        self.member_id = member_id
        self.name = name
        self.email = email
        self.phone = phone
        self.join_date = join_date or datetime.now().strftime("%Y-%m-%d")
        self.debt = debt
        self.is_active = is_active

    def __str__(self) -> str:
        """ייצוג טקסטואלי של החבר"""
        return f"{self.name} ({self.email})"

    def __repr__(self) -> str:
        return f"Member(id={self.member_id}, name='{self.name}')"

    def to_dict(self) -> dict:
        """המרת החבר למילון"""
        return {
            'member_id': self.member_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'join_date': self.join_date,
            'debt': self.debt,
            'is_active': self.is_active
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Member':
        """יצירת אובייקט חבר ממילון"""
        return cls(
            member_id=data.get('member_id'),
            name=data['name'],
            email=data['email'],
            phone=data.get('phone', ''),
            join_date=data.get('join_date'),
            debt=data.get('debt', 0.0),
            is_active=data.get('is_active', True)
        )

    @classmethod
    def from_row(cls, row) -> 'Member':
        """יצירת אובייקט חבר משורת מסד נתונים"""
        # בדיקה אם עמודות קיימות (תאימות לאחור)
        keys = row.keys()
        debt = row['debt'] if 'debt' in keys else 0.0
        is_active = bool(row['is_active']) if 'is_active' in keys else True
        return cls(
            member_id=row['member_id'],
            name=row['name'],
            email=row['email'],
            phone=row['phone'],
            join_date=row['join_date'],
            debt=debt,
            is_active=is_active
        )

    def has_debt(self) -> bool:
        """בדיקה האם לחבר יש חוב"""
        return self.debt > 0

    def get_debt_formatted(self) -> str:
        """החזרת החוב בפורמט מטבע"""
        return f"₪{self.debt:.2f}"
