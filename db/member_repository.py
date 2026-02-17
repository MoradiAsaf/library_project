# db/member_repository.py - מאגר חברים
"""מחלקה לניהול פעולות CRUD על חברים"""

import sqlite3
from typing import List, Optional
from models import Member
from db.database import Database


class MemberRepository:
    """מאגר לניהול חברים במסד הנתונים"""

    def __init__(self, db: Database):
        """
        אתחול המאגר

        :param db: אובייקט מסד נתונים
        """
        self.db = db

    def add(self, member: Member) -> Optional[int]:
        """
        הוספת חבר חדש

        :param member: אובייקט חבר להוספה
        :return: מזהה החבר החדש או None
        """
        try:
            self.db.cursor.execute('''
                INSERT INTO members (name, email, phone, join_date)
                VALUES (?, ?, ?, ?)
            ''', (member.name, member.email, member.phone, member.join_date))
            self.db.commit()
            return self.db.cursor.lastrowid
        except sqlite3.IntegrityError:
            return None

    def get(self, member_id: int) -> Optional[Member]:
        """שליפת חבר לפי מזהה"""
        self.db.cursor.execute('SELECT * FROM members WHERE member_id = ?', (member_id,))
        row = self.db.cursor.fetchone()
        return Member.from_row(row) if row else None

    def get_all(self, include_inactive: bool = False) -> List[Member]:
        """
        שליפת חברים

        :param include_inactive: האם לכלול חברים לא פעילים
        :return: רשימת חברים
        """
        if include_inactive:
            self.db.cursor.execute('SELECT * FROM members ORDER BY name')
        else:
            self.db.cursor.execute('SELECT * FROM members WHERE is_active = 1 ORDER BY name')
        return [Member.from_row(row) for row in self.db.cursor.fetchall()]

    def get_inactive(self) -> List[Member]:
        """שליפת חברים לא פעילים"""
        self.db.cursor.execute('SELECT * FROM members WHERE is_active = 0 ORDER BY name')
        return [Member.from_row(row) for row in self.db.cursor.fetchall()]

    def update(self, member: Member) -> bool:
        """עדכון פרטי חבר"""
        try:
            self.db.cursor.execute('''
                UPDATE members
                SET name = ?, email = ?, phone = ?
                WHERE member_id = ?
            ''', (member.name, member.email, member.phone, member.member_id))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def delete(self, member_id: int) -> bool:
        """
        מחיקת חבר (מחיקה רכה - סימון כלא פעיל)

        :param member_id: מזהה החבר
        :return: True אם הפעולה הצליחה
        """
        try:
            self.db.cursor.execute(
                'UPDATE members SET is_active = 0 WHERE member_id = ?',
                (member_id,)
            )
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def activate(self, member_id: int) -> bool:
        """
        הפעלת חבר מחדש

        :param member_id: מזהה החבר
        :return: True אם הפעולה הצליחה
        """
        try:
            self.db.cursor.execute(
                'UPDATE members SET is_active = 1 WHERE member_id = ?',
                (member_id,)
            )
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def hard_delete(self, member_id: int) -> bool:
        """
        מחיקה קשה (מחיקה מוחלטת מהמסד)

        :param member_id: מזהה החבר
        :return: True אם הפעולה הצליחה
        """
        try:
            self.db.cursor.execute('DELETE FROM members WHERE member_id = ?', (member_id,))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def search(self, query: str, include_inactive: bool = False) -> List[Member]:
        """
        חיפוש חברים לפי שם או אימייל

        :param query: מחרוזת חיפוש
        :param include_inactive: האם לכלול חברים לא פעילים
        :return: רשימת חברים תואמים
        """
        search_query = f"%{query}%"
        if include_inactive:
            self.db.cursor.execute('''
                SELECT * FROM members
                WHERE name LIKE ? OR email LIKE ?
            ''', (search_query, search_query))
        else:
            self.db.cursor.execute('''
                SELECT * FROM members
                WHERE (name LIKE ? OR email LIKE ?) AND is_active = 1
            ''', (search_query, search_query))
        return [Member.from_row(row) for row in self.db.cursor.fetchall()]

    def get_most_active_members(self, limit: int = 5) -> List[tuple]:
        """שליפת החברים הפעילים ביותר (לפי מספר השאלות)"""
        self.db.cursor.execute('''
            SELECT m.name, m.email, COUNT(l.loan_id) as loan_count
            FROM members m
            LEFT JOIN loans l ON m.member_id = l.member_id
            WHERE m.is_active = 1
            GROUP BY m.member_id
            ORDER BY loan_count DESC
            LIMIT ?
        ''', (limit,))
        return self.db.cursor.fetchall()

    def add_debt(self, member_id: int, amount: float) -> bool:
        """
        הוספת חוב לחבר

        :param member_id: מזהה החבר
        :param amount: סכום להוספה
        :return: True אם הפעולה הצליחה
        """
        try:
            self.db.cursor.execute('''
                UPDATE members
                SET debt = debt + ?
                WHERE member_id = ?
            ''', (amount, member_id))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def pay_debt(self, member_id: int, amount: float) -> bool:
        """
        תשלום חוב (מלא או חלקי)

        :param member_id: מזהה החבר
        :param amount: סכום לתשלום
        :return: True אם הפעולה הצליחה
        """
        try:
            # בדיקה שהתשלום לא גבוה מהחוב
            member = self.get(member_id)
            if not member or amount > member.debt:
                return False

            self.db.cursor.execute('''
                UPDATE members
                SET debt = debt - ?
                WHERE member_id = ?
            ''', (amount, member_id))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def clear_debt(self, member_id: int) -> bool:
        """
        איפוס חוב (סימון כשולם)

        :param member_id: מזהה החבר
        :return: True אם הפעולה הצליחה
        """
        try:
            self.db.cursor.execute('''
                UPDATE members
                SET debt = 0
                WHERE member_id = ?
            ''', (member_id,))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def get_members_with_debt(self, include_inactive: bool = False) -> List[Member]:
        """שליפת חברים עם חוב"""
        if include_inactive:
            self.db.cursor.execute('''
                SELECT * FROM members
                WHERE debt > 0
                ORDER BY debt DESC
            ''')
        else:
            self.db.cursor.execute('''
                SELECT * FROM members
                WHERE debt > 0 AND is_active = 1
                ORDER BY debt DESC
            ''')
        return [Member.from_row(row) for row in self.db.cursor.fetchall()]

    def get_total_debt(self) -> float:
        """חישוב סך כל החובות"""
        self.db.cursor.execute('SELECT SUM(debt) FROM members')
        result = self.db.cursor.fetchone()[0]
        return float(result) if result else 0.0
