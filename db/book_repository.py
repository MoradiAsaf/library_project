# db/book_repository.py - מאגר ספרים
"""מחלקה לניהול פעולות CRUD על ספרים"""

import sqlite3
from typing import List, Optional
from models import Book
from db.database import Database


class BookRepository:
    """מאגר לניהול ספרים במסד הנתונים"""

    def __init__(self, db: Database):
        """
        אתחול המאגר

        :param db: אובייקט מסד נתונים
        """
        self.db = db

    def add(self, book: Book) -> bool:
        """
        הוספת ספר חדש

        :param book: אובייקט ספר להוספה
        :return: True אם ההוספה הצליחה
        """
        try:
            self.db.cursor.execute('''
                INSERT INTO books (isbn, title, author, genre, publication_year, status, added_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (book.isbn, book.title, book.author, book.genre,
                  book.publication_year, book.status, book.added_date))
            self.db.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get(self, isbn: str) -> Optional[Book]:
        """
        שליפת ספר לפי ISBN

        :param isbn: מספר ISBN
        :return: אובייקט ספר או None
        """
        self.db.cursor.execute('SELECT * FROM books WHERE isbn = ?', (isbn,))
        row = self.db.cursor.fetchone()
        return Book.from_row(row) if row else None

    def get_all(self) -> List[Book]:
        """שליפת כל הספרים"""
        self.db.cursor.execute('SELECT * FROM books ORDER BY title')
        return [Book.from_row(row) for row in self.db.cursor.fetchall()]

    def update(self, book: Book) -> bool:
        """
        עדכון פרטי ספר

        :param book: אובייקט ספר עם הפרטים המעודכנים
        :return: True אם העדכון הצליח
        """
        try:
            self.db.cursor.execute('''
                UPDATE books
                SET title = ?, author = ?, genre = ?, publication_year = ?, status = ?
                WHERE isbn = ?
            ''', (book.title, book.author, book.genre,
                  book.publication_year, book.status, book.isbn))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def delete(self, isbn: str) -> bool:
        """
        מחיקת ספר

        :param isbn: מספר ISBN למחיקה
        :return: True אם המחיקה הצליחה
        """
        try:
            self.db.cursor.execute('DELETE FROM books WHERE isbn = ?', (isbn,))
            self.db.commit()
            return self.db.cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def search(self, query: str, field: str = "all") -> List[Book]:
        """
        חיפוש ספרים

        :param query: מחרוזת חיפוש
        :param field: שדה לחיפוש (title/author/isbn/all)
        :return: רשימת ספרים שנמצאו
        """
        query = f"%{query}%"

        if field == "title":
            self.db.cursor.execute('SELECT * FROM books WHERE title LIKE ?', (query,))
        elif field == "author":
            self.db.cursor.execute('SELECT * FROM books WHERE author LIKE ?', (query,))
        elif field == "isbn":
            self.db.cursor.execute('SELECT * FROM books WHERE isbn LIKE ?', (query,))
        else:
            self.db.cursor.execute('''
                SELECT * FROM books
                WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ?
            ''', (query, query, query))

        return [Book.from_row(row) for row in self.db.cursor.fetchall()]

    def get_by_status(self, status: str) -> List[Book]:
        """שליפת ספרים לפי סטטוס"""
        self.db.cursor.execute('SELECT * FROM books WHERE status = ?', (status,))
        return [Book.from_row(row) for row in self.db.cursor.fetchall()]

    def get_by_genre(self, genre: str) -> List[Book]:
        """שליפת ספרים לפי ז'אנר"""
        self.db.cursor.execute('SELECT * FROM books WHERE genre = ?', (genre,))
        return [Book.from_row(row) for row in self.db.cursor.fetchall()]

    def get_all_genres(self) -> List[str]:
        """שליפת כל הז'אנרים הקיימים"""
        self.db.cursor.execute(
            'SELECT DISTINCT genre FROM books WHERE genre IS NOT NULL AND genre != ""'
        )
        return [row[0] for row in self.db.cursor.fetchall()]

    def get_count_by_genre(self) -> List[tuple]:
        """שליפת מספר ספרים לפי ז'אנר"""
        self.db.cursor.execute('''
            SELECT genre, COUNT(*) as count
            FROM books
            WHERE genre IS NOT NULL AND genre != ''
            GROUP BY genre
            ORDER BY count DESC
        ''')
        return self.db.cursor.fetchall()
