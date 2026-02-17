# services/loan_service.py - שירות השאלות
"""
שירות לניהול השאלות - מפריד לוגיקה עסקית מהממשק
"""

from datetime import date, timedelta
from typing import Optional, Tuple
from models import User, Loan
from db.loan_repository import LoanRepository
from db.log_repository import LogRepository


class LoanService:
    """שירות לניהול השאלות"""

    # קודי תוצאה
    SUCCESS = "success"
    ERROR_BOOK_NOT_AVAILABLE = "book_not_available"
    ERROR_DATABASE = "database_error"
    ERROR_INVALID_DATE = "invalid_date"

    def __init__(self, loan_repo: LoanRepository, log_repo: LogRepository):
        """
        אתחול השירות

        :param loan_repo: מאגר השאלות
        :param log_repo: מאגר לוגים
        """
        self.loan_repo = loan_repo
        self.log_repo = log_repo

    def create_loan(self, book_isbn: str, member_id: int,
                    return_date: date, created_by_user: User) -> Tuple[bool, str]:
        """
        יצירת השאלה חדשה

        :param book_isbn: מזהה הספר
        :param member_id: מזהה החבר
        :param return_date: תאריך החזרה
        :param created_by_user: המשתמש שיוצר את ההשאלה
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        # בדיקת תאריך תקין (שימוש ב-date בלבד למניעת בעיות זמן)
        today = date.today()
        if return_date < today:
            return False, self.ERROR_INVALID_DATE

        # חישוב מספר ימים מתאריך ההחזרה
        days = (return_date - today).days

        # יצירת אובייקט השאלה
        loan = Loan(
            book_isbn=book_isbn,
            member_id=member_id,
            days=days
        )

        loan_id = self.loan_repo.add(loan)
        if loan_id:
            self.log_repo.log(
                "השאלה חדשה",
                f"ספר {book_isbn} הושאל לחבר {member_id} ל-{days} ימים",
                created_by_user.user_id if created_by_user else None,
                created_by_user.username if created_by_user else None
            )
            return True, self.SUCCESS
        return False, self.ERROR_BOOK_NOT_AVAILABLE

    def return_book(self, loan_id: int, returned_by_user: User) -> Tuple[bool, float]:
        """
        החזרת ספר

        :param loan_id: מזהה ההשאלה
        :param returned_by_user: המשתמש שמבצע את ההחזרה
        :return: tuple של (הצלחה, סכום קנס)
        """
        success, fine = self.loan_repo.return_book(loan_id)
        if success:
            self.log_repo.log(
                "החזרת ספר",
                f"הוחזר ספר (השאלה מס' {loan_id})" + (f" - קנס: ₪{fine:.2f}" if fine > 0 else ""),
                returned_by_user.user_id if returned_by_user else None,
                returned_by_user.username if returned_by_user else None
            )
        return success, fine

    def get_active_loans(self) -> list:
        """שליפת השאלות פעילות"""
        return self.loan_repo.get_active()

    def get_overdue_loans(self) -> list:
        """שליפת השאלות באיחור"""
        return self.loan_repo.get_overdue()

    @staticmethod
    def calculate_days_from_date(return_date: date) -> int:
        """
        חישוב מספר ימים מהיום עד תאריך ההחזרה

        :param return_date: תאריך החזרה
        :return: מספר ימים (שלילי אם התאריך בעבר)
        """
        today = date.today()
        return (return_date - today).days

    @staticmethod
    def get_default_return_date(days: int = 14) -> date:
        """
        חישוב תאריך החזרה ברירת מחדל

        :param days: מספר ימים מהיום
        :return: תאריך החזרה
        """
        return date.today() + timedelta(days=days)
