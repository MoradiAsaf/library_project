# models/loan.py - מחלקת השאלה
"""מחלקה המייצגת השאלה של ספר"""

from datetime import datetime, timedelta


class Loan:
    """מחלקה המייצגת השאלה של ספר"""

    DEFAULT_LOAN_DAYS = 14  # ברירת מחדל - 14 יום להשאלה
    FINE_PER_DAY = 1.0  # קנס ליום איחור (בשקלים)

    # מיפוי סטטוסים לעברית
    STATUS_MAP = {
        'active': 'פעיל',
        'returned': 'הוחזר',
        'overdue': 'באיחור'
    }

    def __init__(self, book_isbn: str, member_id: int, loan_date: str = None,
                 return_date: str = None, actual_return_date: str = None,
                 status: str = "active", loan_id: int = None):
        """
        אתחול אובייקט השאלה

        :param book_isbn: מספר ISBN של הספר
        :param member_id: מזהה החבר
        :param loan_date: תאריך השאלה
        :param return_date: תאריך החזרה משוער
        :param actual_return_date: תאריך החזרה בפועל
        :param status: סטטוס (active/returned/overdue)
        :param loan_id: מזהה ההשאלה
        """
        self.loan_id = loan_id
        self.book_isbn = book_isbn
        self.member_id = member_id
        self.loan_date = loan_date or datetime.now().strftime("%Y-%m-%d")

        # חישוב תאריך החזרה משוער אם לא סופק
        if return_date:
            self.return_date = return_date
        else:
            loan_dt = datetime.strptime(self.loan_date, "%Y-%m-%d")
            self.return_date = (loan_dt + timedelta(days=self.DEFAULT_LOAN_DAYS)).strftime("%Y-%m-%d")

        self.actual_return_date = actual_return_date
        self.status = status

    def __str__(self) -> str:
        """ייצוג טקסטואלי של ההשאלה"""
        status_text = self.STATUS_MAP.get(self.status, self.status)
        return f"השאלה #{self.loan_id}: ספר {self.book_isbn} לחבר {self.member_id} - {status_text}"

    def __repr__(self) -> str:
        return f"Loan(id={self.loan_id}, book='{self.book_isbn}', member={self.member_id})"

    def to_dict(self) -> dict:
        """המרת ההשאלה למילון"""
        return {
            'loan_id': self.loan_id,
            'book_isbn': self.book_isbn,
            'member_id': self.member_id,
            'loan_date': self.loan_date,
            'return_date': self.return_date,
            'actual_return_date': self.actual_return_date,
            'status': self.status
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Loan':
        """יצירת אובייקט השאלה ממילון"""
        return cls(
            loan_id=data.get('loan_id'),
            book_isbn=data['book_isbn'],
            member_id=data['member_id'],
            loan_date=data.get('loan_date'),
            return_date=data.get('return_date'),
            actual_return_date=data.get('actual_return_date'),
            status=data.get('status', 'active')
        )

    @classmethod
    def from_row(cls, row) -> 'Loan':
        """יצירת אובייקט השאלה משורת מסד נתונים"""
        return cls(
            loan_id=row['loan_id'],
            book_isbn=row['book_isbn'],
            member_id=row['member_id'],
            loan_date=row['loan_date'],
            return_date=row['return_date'],
            actual_return_date=row['actual_return_date'],
            status=row['status']
        )

    def is_overdue(self) -> bool:
        """בדיקה האם ההשאלה באיחור"""
        if self.status == "returned":
            return False
        today = datetime.now().date()
        return_dt = datetime.strptime(self.return_date, "%Y-%m-%d").date()
        return today > return_dt

    def days_overdue(self) -> int:
        """חישוב מספר ימי האיחור"""
        if not self.is_overdue():
            return 0
        today = datetime.now().date()
        return_dt = datetime.strptime(self.return_date, "%Y-%m-%d").date()
        return (today - return_dt).days

    def calculate_fine(self) -> float:
        """חישוב קנס לאיחור"""
        return self.days_overdue() * self.FINE_PER_DAY

    def mark_returned(self) -> None:
        """סימון ההשאלה כמוחזרת"""
        self.actual_return_date = datetime.now().strftime("%Y-%m-%d")
        self.status = "returned"

    def update_status(self) -> None:
        """עדכון סטטוס ההשאלה לפי התאריך"""
        if self.status != "returned" and self.is_overdue():
            self.status = "overdue"

    def get_status_hebrew(self) -> str:
        """החזרת סטטוס בעברית"""
        if self.status == 'active' and self.is_overdue():
            return 'באיחור'
        return self.STATUS_MAP.get(self.status, self.status)
