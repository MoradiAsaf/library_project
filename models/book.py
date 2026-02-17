# models/book.py - מחלקת ספר
"""מחלקה המייצגת ספר בספרייה"""

from datetime import datetime


class Book:
    """מחלקה המייצגת ספר בספרייה"""

    def __init__(self, isbn: str, title: str, author: str, genre: str = "",
                 publication_year: int = None, status: str = "available",
                 added_date: str = None):
        """
        אתחול אובייקט ספר

        :param isbn: מספר ISBN ייחודי (13 ספרות)
        :param title: שם הספר
        :param author: שם המחבר
        :param genre: ז'אנר הספר
        :param publication_year: שנת הוצאה
        :param status: סטטוס (available/borrowed)
        :param added_date: תאריך הוספה למערכת
        """
        self.isbn = isbn
        self.title = title
        self.author = author
        self.genre = genre
        self.publication_year = publication_year
        self.status = status
        self.added_date = added_date or datetime.now().strftime("%Y-%m-%d")

    def __str__(self) -> str:
        """ייצוג טקסטואלי של הספר"""
        status_heb = "זמין" if self.status == "available" else "מושאל"
        return f"'{self.title}' מאת {self.author} ({self.publication_year}) - {status_heb}"

    def __repr__(self) -> str:
        return f"Book(isbn='{self.isbn}', title='{self.title}')"

    def to_dict(self) -> dict:
        """המרת הספר למילון"""
        return {
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author,
            'genre': self.genre,
            'publication_year': self.publication_year,
            'status': self.status,
            'added_date': self.added_date
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Book':
        """יצירת אובייקט ספר ממילון"""
        return cls(
            isbn=data['isbn'],
            title=data['title'],
            author=data['author'],
            genre=data.get('genre', ''),
            publication_year=data.get('publication_year'),
            status=data.get('status', 'available'),
            added_date=data.get('added_date')
        )

    @classmethod
    def from_row(cls, row) -> 'Book':
        """יצירת אובייקט ספר משורת מסד נתונים"""
        return cls(
            isbn=row['isbn'],
            title=row['title'],
            author=row['author'],
            genre=row['genre'],
            publication_year=row['publication_year'],
            status=row['status'],
            added_date=row['added_date']
        )

    def is_available(self) -> bool:
        """בדיקה האם הספר זמין להשאלה"""
        return self.status == "available"

    def get_status_hebrew(self) -> str:
        """החזרת סטטוס בעברית"""
        return "זמין" if self.status == "available" else "מושאל"
