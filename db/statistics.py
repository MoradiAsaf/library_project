# db/statistics.py - סטטיסטיקות
"""מחלקה לשליפת סטטיסטיקות מהמערכת"""

from datetime import datetime
from db.database import Database


class StatisticsRepository:
    """מאגר לסטטיסטיקות המערכת"""

    def __init__(self, db: Database):
        """
        אתחול המאגר

        :param db: אובייקט מסד נתונים
        """
        self.db = db

    def get_all(self) -> dict:
        """שליפת כל הסטטיסטיקות"""
        stats = {}

        # מספר ספרים כולל
        self.db.cursor.execute('SELECT COUNT(*) FROM books')
        stats['total_books'] = self.db.cursor.fetchone()[0]

        # ספרים זמינים
        self.db.cursor.execute('SELECT COUNT(*) FROM books WHERE status = "available"')
        stats['available_books'] = self.db.cursor.fetchone()[0]

        # ספרים מושאלים
        self.db.cursor.execute('SELECT COUNT(*) FROM books WHERE status = "borrowed"')
        stats['borrowed_books'] = self.db.cursor.fetchone()[0]

        # מספר חברים
        self.db.cursor.execute('SELECT COUNT(*) FROM members')
        stats['total_members'] = self.db.cursor.fetchone()[0]

        # השאלות פעילות (כולל באיחור)
        self.db.cursor.execute('SELECT COUNT(*) FROM loans WHERE status IN ("active", "overdue")')
        stats['active_loans'] = self.db.cursor.fetchone()[0]

        # השאלות באיחור
        today = datetime.now().strftime("%Y-%m-%d")
        self.db.cursor.execute('''
            SELECT COUNT(*) FROM loans
            WHERE status IN ('active', 'overdue') AND return_date < ?
        ''', (today,))
        stats['overdue_loans'] = self.db.cursor.fetchone()[0]

        # סה"כ השאלות
        self.db.cursor.execute('SELECT COUNT(*) FROM loans')
        stats['total_loans'] = self.db.cursor.fetchone()[0]

        return stats
