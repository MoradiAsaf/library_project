# gui/app.py - אפליקציית הספרייה הראשית
"""מחלקת האפליקציה הראשית"""

import tkinter as tk
from tkinter import ttk

from db import (Database, BookRepository, MemberRepository, LoanRepository,
                StatisticsRepository, UserRepository, LogRepository)
from gui.theme import ThemeManager
from gui.styles import StyleManager
from models import User


class LibraryApp:
    """מחלקה ראשית לאפליקציית הספרייה"""

    def __init__(self, root: tk.Tk):
        """
        אתחול האפליקציה

        :param root: חלון Tkinter ראשי
        """
        self.root = root
        self.root.title("מערכת ניהול ספרייה אישית")
        self.root.minsize(1000, 650)

        # מרכוז החלון במסך
        self._center_window(1200, 750)

        # מסד נתונים ומאגרים
        self.db = Database("library.db")
        self.book_repo = BookRepository(self.db)
        self.member_repo = MemberRepository(self.db)
        self.loan_repo = LoanRepository(self.db)
        self.stats_repo = StatisticsRepository(self.db)
        self.user_repo = UserRepository(self.db)
        self.log_repo = LogRepository(self.db)

        # משתמש מחובר (None = לא מחובר)
        self.current_user = None

        # ערכות נושא וסגנונות
        self.theme = ThemeManager()
        self.style_manager = StyleManager(self.theme)

        # עדכון סטטוס איחורים
        self.loan_repo.update_overdue_status()

        # מסגרת תוכן
        self.content_frame = ttk.Frame(self.root)
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        # עמוד נוכחי
        self.current_page = None

        # הצגת עמוד ברוכים הבאים
        self._apply_theme()
        self.show_welcome()

    def _center_window(self, width: int, height: int) -> None:
        """
        מרכוז החלון במסך עם התחשבות בשורת המשימות

        :param width: רוחב החלון
        :param height: גובה החלון
        """
        # עדכון החלון לקבלת מידות מדויקות
        self.root.update_idletasks()

        # קבלת מידות המסך
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # הקטנת גובה אם החלון גדול מדי למסך (להשאיר מקום לשורת המשימות)
        taskbar_height = 50  # גובה משוער של שורת המשימות
        max_height = screen_height - taskbar_height

        if height > max_height:
            height = max_height

        # חישוב מיקום מרכזי
        x = (screen_width - width) // 2
        y = (screen_height - height - taskbar_height) // 2

        # וידוא שהחלון לא יוצא מגבולות המסך
        if x < 0:
            x = 0
        if y < 0:
            y = 0

        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _apply_theme(self) -> None:
        """החלת ערכת הנושא"""
        self.style_manager.apply()
        self.root.configure(bg=self.theme.get('bg'))

    def _clear_content(self) -> None:
        """ניקוי התוכן"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        self.current_page = None

    def _update_title(self) -> None:
        """עדכון כותרת החלון עם שם המשתמש"""
        if self.current_user:
            self.root.title(f"מערכת ניהול ספרייה אישית - {self.current_user.full_name}")
        else:
            self.root.title("מערכת ניהול ספרייה אישית")

    # ================== אימות משתמשים ==================

    def login(self, username: str, password: str):
        """
        התחברות למערכת

        :param username: שם משתמש
        :param password: סיסמה
        :return: אובייקט משתמש אם הצליח, אחרת None
        """
        user = self.user_repo.authenticate(username, password)
        if user:
            self.current_user = user
            self._update_title()
            self.log_repo.log(
                LogRepository.ACTION_LOGIN,
                f"משתמש {user.username} התחבר למערכת",
                user.user_id,
                user.username
            )
        return user

    def logout(self) -> None:
        """התנתקות מהמערכת"""
        if self.current_user:
            self.log_repo.log(
                LogRepository.ACTION_LOGOUT,
                f"משתמש {self.current_user.username} התנתק מהמערכת",
                self.current_user.user_id,
                self.current_user.username
            )
        self.current_user = None
        self._update_title()
        self.show_welcome()

    def register(self, username: str, password: str, email: str, full_name: str):
        """
        הרשמת משתמש חדש

        :return: אובייקט משתמש אם הצליח, אחרת None
        """
        # בדיקה אם שם משתמש קיים
        if self.user_repo.username_exists(username):
            return None

        # יצירת משתמש חדש
        password_hash, _ = User.hash_password(password)
        new_user = User(
            username=username,
            password_hash=password_hash,
            email=email,
            full_name=full_name
        )

        user_id = self.user_repo.add(new_user)
        if user_id:
            new_user.user_id = user_id
            self.current_user = new_user
            self._update_title()

            self.log_repo.log(
                LogRepository.ACTION_REGISTER,
                f"משתמש חדש נרשם: {username}",
                user_id,
                username
            )
            return new_user

        return None

    def log_action(self, action: str, details: str = "") -> None:
        """
        רישום פעולה בלוג המערכת

        :param action: סוג הפעולה
        :param details: פרטים נוספים
        """
        user_id = self.current_user.user_id if self.current_user else None
        username = self.current_user.username if self.current_user else "אורח"
        self.log_repo.log(action, details, user_id, username)

    # ================== ניווט ==================

    def toggle_theme(self) -> None:
        """החלפת ערכת נושא"""
        self.theme.toggle()
        self._apply_theme()
        if self.current_user:
            self.show_main_menu()
        else:
            self.show_welcome()

    def show_welcome(self) -> None:
        """הצגת עמוד ברוכים הבאים"""
        self._clear_content()
        from gui.pages import WelcomePage
        self.current_page = WelcomePage(self.content_frame, self)

    def show_login(self) -> None:
        """הצגת דיאלוג התחברות"""
        from gui.dialogs import LoginDialog

        dialog = LoginDialog(
            self.root,
            on_login=self.login
        )
        self.root.wait_window(dialog)

        if dialog.result:
            self.show_main_menu()

    def show_register(self) -> None:
        """הצגת דיאלוג הרשמה"""
        from gui.dialogs import RegisterDialog

        dialog = RegisterDialog(
            self.root,
            on_register=self.register,
            on_back_to_login=self.show_login
        )
        self.root.wait_window(dialog)

        if dialog.result:
            self.show_main_menu()

    def show_guest_books(self) -> None:
        """הצגת עמוד ספרים לאורחים"""
        self._clear_content()
        from gui.pages import GuestBooksPage
        self.current_page = GuestBooksPage(self.content_frame, self)

    def show_main_menu(self) -> None:
        """הצגת התפריט הראשי"""
        if not self.current_user:
            self.show_welcome()
            return

        self._clear_content()
        from gui.pages import MainMenuPage
        self.current_page = MainMenuPage(self.content_frame, self)

    def show_books(self) -> None:
        """הצגת עמוד ספרים"""
        if not self.current_user:
            self.show_welcome()
            return

        self._clear_content()
        from gui.pages import BooksPage
        self.current_page = BooksPage(self.content_frame, self)

    def show_members(self) -> None:
        """הצגת עמוד חברים"""
        if not self.current_user:
            self.show_welcome()
            return

        self._clear_content()
        from gui.pages import MembersPage
        self.current_page = MembersPage(self.content_frame, self)

    def show_loans(self) -> None:
        """הצגת עמוד השאלות"""
        if not self.current_user:
            self.show_welcome()
            return

        self._clear_content()
        from gui.pages import LoansPage
        self.current_page = LoansPage(self.content_frame, self)

    def show_reports(self) -> None:
        """הצגת עמוד דוחות"""
        if not self.current_user:
            self.show_welcome()
            return

        self._clear_content()
        from gui.pages import ReportsPage
        self.current_page = ReportsPage(self.content_frame, self)
