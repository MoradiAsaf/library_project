# services/book_service.py - שירות ספרים
"""
שירות לניהול ספרים - מפריד לוגיקה עסקית מהממשק
"""

from typing import Optional, Tuple
from models import Book, User
from db.book_repository import BookRepository
from db.log_repository import LogRepository


class BookService:
    """שירות לניהול ספרים"""

    # קודי תוצאה
    SUCCESS = "success"
    ERROR_ISBN_EXISTS = "isbn_exists"
    ERROR_DATABASE = "database_error"

    def __init__(self, book_repo: BookRepository, log_repo: LogRepository):
        """
        אתחול השירות

        :param book_repo: מאגר ספרים
        :param log_repo: מאגר לוגים
        """
        self.book_repo = book_repo
        self.log_repo = log_repo

    def add_book(self, book: Book, added_by_user: User) -> Tuple[bool, str]:
        """
        הוספת ספר חדש

        :param book: אובייקט הספר
        :param added_by_user: המשתמש שמוסיף
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        if self.book_repo.add(book):
            self.log_repo.log(
                "הוספת ספר",
                f"נוסף ספר: {book.title} ({book.isbn})",
                added_by_user.user_id if added_by_user else None,
                added_by_user.username if added_by_user else None
            )
            return True, self.SUCCESS
        return False, self.ERROR_ISBN_EXISTS

    def update_book(self, book: Book, updated_by_user: User) -> Tuple[bool, str]:
        """
        עדכון ספר קיים

        :param book: אובייקט הספר המעודכן
        :param updated_by_user: המשתמש שמעדכן
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        if self.book_repo.update(book):
            self.log_repo.log(
                "עריכת ספר",
                f"עודכן ספר: {book.title} ({book.isbn})",
                updated_by_user.user_id if updated_by_user else None,
                updated_by_user.username if updated_by_user else None
            )
            return True, self.SUCCESS
        return False, self.ERROR_DATABASE

    def delete_book(self, isbn: str, book_title: str,
                    deleted_by_user: User) -> bool:
        """
        מחיקת ספר

        :param isbn: מזהה הספר
        :param book_title: שם הספר
        :param deleted_by_user: המשתמש שמוחק
        :return: האם הפעולה הצליחה
        """
        if self.book_repo.delete(isbn):
            self.log_repo.log(
                "מחיקת ספר",
                f"נמחק ספר: {book_title} ({isbn})",
                deleted_by_user.user_id if deleted_by_user else None,
                deleted_by_user.username if deleted_by_user else None
            )
            return True
        return False

    def get_book(self, isbn: str) -> Optional[Book]:
        """שליפת ספר לפי ISBN"""
        return self.book_repo.get(isbn)

    def get_all_books(self) -> list:
        """שליפת כל הספרים"""
        return self.book_repo.get_all()

    def get_available_books(self) -> list:
        """שליפת ספרים זמינים להשאלה"""
        return self.book_repo.get_by_status('available')
