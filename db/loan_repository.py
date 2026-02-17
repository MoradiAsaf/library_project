# db/loan_repository.py - מאגר השאלות
"""מחלקה לניהול פעולות CRUD על השאלות"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Tuple
from models import Loan
from db.database import Database


class LoanRepository:
    """מאגר לניהול השאלות במסד הנתונים"""

    def __init__(self, db: Database):
        """
        אתחול המאגר

        :param db: אובייקט מסד נתונים
        """
        self.db = db

    def add(self, loan: Loan) -> Optional[int]:
        """
        הוספת השאלה חדשה

        :param loan: אובייקט השאלה
        :return: מזהה ההשאלה או None
        """
        try:
            self.db.cursor.execute('''
                INSERT INTO loans (book_isbn, member_id, loan_date, return_date, actual_return_date, status)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (loan.book_isbn, loan.member_id, loan.loan_date,
                  loan.return_date, loan.actual_return_date, loan.status))

            # עדכון סטטוס הספר ל"מושאל"
            self.db.cursor.execute(
                "UPDATE books SET status = 'borrowed' WHERE isbn = ?",
                (loan.book_isbn,)
            )

            self.db.commit()
            return self.db.cursor.lastrowid
        except sqlite3.Error:
            return None

    def get(self, loan_id: int) -> Optional[Loan]:
        """שליפת השאלה לפי מזהה"""
        self.db.cursor.execute('SELECT * FROM loans WHERE loan_id = ?', (loan_id,))
        row = self.db.cursor.fetchone()
        return Loan.from_row(row) if row else None

    def get_all(self) -> List[Loan]:
        """שליפת כל ההשאלות"""
        self.db.cursor.execute('SELECT * FROM loans ORDER BY loan_date DESC')
        return [Loan.from_row(row) for row in self.db.cursor.fetchall()]

    def get_active(self) -> List[Loan]:
        """שליפת השאלות פעילות"""
        self.db.cursor.execute('''
            SELECT * FROM loans
            WHERE status IN ('active', 'overdue')
            ORDER BY return_date
        ''')
        return [Loan.from_row(row) for row in self.db.cursor.fetchall()]

    def get_active_by_member(self, member_id: int) -> List[Loan]:
        """
        שליפת השאלות פעילות של חבר מסוים

        :param member_id: מזהה החבר
        :return: רשימת השאלות פעילות
        """
        self.db.cursor.execute('''
            SELECT * FROM loans
            WHERE member_id = ? AND status IN ('active', 'overdue')
            ORDER BY return_date
        ''', (member_id,))
        return [Loan.from_row(row) for row in self.db.cursor.fetchall()]

    def get_overdue(self) -> List[Loan]:
        """שליפת השאלות באיחור"""
        today = datetime.now().strftime("%Y-%m-%d")
        self.db.cursor.execute('''
            SELECT * FROM loans
            WHERE status = 'active' AND return_date < ?
        ''', (today,))
        loans = []
        for row in self.db.cursor.fetchall():
            loan = Loan.from_row(row)
            loan.status = 'overdue'
            loans.append(loan)
        return loans

    def return_book(self, loan_id: int) -> tuple:
        """
        החזרת ספר - מחזיר גם את סכום הקנס אם יש

        :param loan_id: מזהה ההשאלה
        :return: tuple של (הצלחה, סכום קנס)
        """
        try:
            loan = self.get(loan_id)
            if not loan:
                return False, 0.0

            # חישוב קנס אם יש איחור
            fine = loan.calculate_fine()

            today = datetime.now().strftime("%Y-%m-%d")
            self.db.cursor.execute('''
                UPDATE loans
                SET actual_return_date = ?, status = 'returned'
                WHERE loan_id = ?
            ''', (today, loan_id))

            # עדכון סטטוס הספר ל"זמין"
            self.db.cursor.execute(
                "UPDATE books SET status = 'available' WHERE isbn = ?",
                (loan.book_isbn,)
            )

            # הוספת קנס לחוב של החבר אם יש איחור
            if fine > 0:
                self.db.cursor.execute('''
                    UPDATE members
                    SET debt = debt + ?
                    WHERE member_id = ?
                ''', (fine, loan.member_id))

            self.db.commit()
            return True, fine
        except sqlite3.Error:
            return False, 0.0

    def update_overdue_status(self) -> int:
        """עדכון סטטוס השאלות באיחור"""
        today = datetime.now().strftime("%Y-%m-%d")
        self.db.cursor.execute('''
            UPDATE loans
            SET status = 'overdue'
            WHERE status = 'active' AND return_date < ?
        ''', (today,))
        self.db.commit()
        return self.db.cursor.rowcount

    def get_by_member(self, member_id: int) -> List[Loan]:
        """שליפת השאלות של חבר מסוים"""
        self.db.cursor.execute('''
            SELECT * FROM loans
            WHERE member_id = ?
            ORDER BY loan_date DESC
        ''', (member_id,))
        return [Loan.from_row(row) for row in self.db.cursor.fetchall()]

    def get_details(self) -> List[Tuple]:
        """שליפת פרטי השאלות מלאים עם JOIN"""
        self.db.cursor.execute('''
            SELECT
                l.loan_id,
                b.title,
                b.isbn,
                m.name,
                m.member_id,
                l.loan_date,
                l.return_date,
                l.actual_return_date,
                l.status
            FROM loans l
            JOIN books b ON l.book_isbn = b.isbn
            JOIN members m ON l.member_id = m.member_id
            ORDER BY l.loan_date DESC
        ''')
        return self.db.cursor.fetchall()

    def get_active_details(self) -> List[Tuple]:
        """שליפת פרטי השאלות פעילות מלאים"""
        self.db.cursor.execute('''
            SELECT
                l.loan_id,
                b.title,
                b.isbn,
                m.name,
                m.member_id,
                l.loan_date,
                l.return_date,
                l.status
            FROM loans l
            JOIN books b ON l.book_isbn = b.isbn
            JOIN members m ON l.member_id = m.member_id
            WHERE l.status IN ('active', 'overdue')
            ORDER BY l.return_date
        ''')
        return self.db.cursor.fetchall()

    def get_fines(self) -> List[Tuple]:
        """חישוב קנסות להשאלות באיחור"""
        today = datetime.now().strftime("%Y-%m-%d")
        self.db.cursor.execute('''
            SELECT
                l.loan_id,
                b.title,
                m.name,
                l.return_date,
                julianday(?) - julianday(l.return_date) as days_overdue
            FROM loans l
            JOIN books b ON l.book_isbn = b.isbn
            JOIN members m ON l.member_id = m.member_id
            WHERE l.status IN ('active', 'overdue') AND l.return_date < ?
        ''', (today, today))
        return self.db.cursor.fetchall()

    def get_member_fines(self, member_id: int) -> float:
        """חישוב סך הקנסות של חבר"""
        today = datetime.now().strftime("%Y-%m-%d")
        self.db.cursor.execute('''
            SELECT SUM(julianday(?) - julianday(return_date)) as total_days
            FROM loans
            WHERE member_id = ? AND status IN ('active', 'overdue') AND return_date < ?
        ''', (today, member_id, today))
        result = self.db.cursor.fetchone()[0]
        return float(result) * Loan.FINE_PER_DAY if result else 0.0

    def get_by_month(self) -> List[Tuple]:
        """שליפת השאלות לפי חודש"""
        self.db.cursor.execute('''
            SELECT strftime('%Y-%m', loan_date) as month, COUNT(*) as count
            FROM loans
            GROUP BY month
            ORDER BY month DESC
            LIMIT 12
        ''')
        return self.db.cursor.fetchall()

    def get_popular_books(self, limit: int = 5) -> List[Tuple]:
        """שליפת הספרים הפופולריים ביותר"""
        self.db.cursor.execute('''
            SELECT b.title, b.author, COUNT(l.loan_id) as loan_count
            FROM books b
            LEFT JOIN loans l ON b.isbn = l.book_isbn
            GROUP BY b.isbn
            ORDER BY loan_count DESC
            LIMIT ?
        ''', (limit,))
        return self.db.cursor.fetchall()
