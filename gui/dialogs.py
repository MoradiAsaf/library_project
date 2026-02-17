# gui/dialogs.py - דיאלוגים
"""
דיאלוגים לממשק המשתמש

מבנה MVC:
- הדיאלוגים אחראים רק על איסוף קלט והצגת נתונים
- הלוגיקה העסקית מנוהלת על ידי מחלקות Service
- ולידציה בסיסית מתבצעת בדיאלוג, לוגיקה עסקית בשירות
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional
from datetime import date, timedelta

from models import Book, Member
from utils import Validator, clean_isbn
from gui.widgets import ModernButton, FormField

# =============================================================================
# קבועים - Constants
# =============================================================================

# מצב דיבאג - מאפשר מילוי אוטומטי של פרטי אדמין (לדמו בלבד!)
# להפעלה: שנה ל-True לצורך בדיקות
DEBUG = False

# גדלי חלונות
DEFAULT_DIALOG_WIDTH = 400
DEFAULT_DIALOG_HEIGHT = 500
BOOK_DIALOG_WIDTH = 450
BOOK_DIALOG_HEIGHT = 600
MEMBER_DIALOG_WIDTH = 400
MEMBER_DIALOG_HEIGHT = 500
LOAN_DIALOG_WIDTH = 500
LOAN_DIALOG_HEIGHT = 450
LOGIN_DIALOG_WIDTH = 400
LOGIN_DIALOG_HEIGHT = 400
REGISTER_DIALOG_WIDTH = 450
REGISTER_DIALOG_HEIGHT = 500
USER_MANAGEMENT_DIALOG_WIDTH = 700
USER_MANAGEMENT_DIALOG_HEIGHT = 500
ADD_USER_DIALOG_WIDTH = 400
ADD_USER_DIALOG_HEIGHT = 550
RESET_PASSWORD_DIALOG_WIDTH = 350
RESET_PASSWORD_DIALOG_HEIGHT = 350

# גדלי רכיבים
ENTRY_WIDTH = 30
WIDE_ENTRY_WIDTH = 35
COMBO_WIDTH = 50
FORM_FIELD_WIDTH = 27

# ריווחים
DEFAULT_PADDING = 25
SMALL_PADDING = 20
LARGE_PADDING = 30
BUTTON_PADDING = 10
FIELD_VERTICAL_PADDING = 5
FIELD_VERTICAL_PADDING_LARGE = 8

# ימי השאלה ברירת מחדל
DEFAULT_LOAN_DAYS = 14

# צבעים
COLOR_SUCCESS = '#27ae60'
COLOR_WARNING = '#f39c12'
COLOR_ERROR = '#e74c3c'
COLOR_PRIMARY = '#3498db'
COLOR_SECONDARY = '#95a5a6'


# =============================================================================
# מחלקת בסיס לדיאלוגים - BaseDialog
# =============================================================================

class BaseDialog(tk.Toplevel):
    """
    מחלקת בסיס לכל הדיאלוגים במערכת

    מספקת פונקציונליות משותפת:
    - הגדרת מודליות
    - מיקום במרכז המסך
    - יצירת frame ראשי עם padding
    - סגירה בלחיצה על Escape
    """

    def __init__(self, parent, title: str, width: int = DEFAULT_DIALOG_WIDTH,
                 height: int = DEFAULT_DIALOG_HEIGHT, padding: int = DEFAULT_PADDING,
                 resizable: bool = False):
        """
        אתחול דיאלוג בסיס

        :param parent: חלון אב
        :param title: כותרת החלון
        :param width: רוחב החלון
        :param height: גובה החלון
        :param padding: ריווח פנימי
        :param resizable: האם ניתן לשנות גודל
        """
        super().__init__(parent)

        self.title(title)
        self.geometry(f"{width}x{height}")
        self.resizable(resizable, resizable)
        self.transient(parent)
        self.grab_set()

        # מיקום במרכז המסך
        self._center_window(width, height)

        # יצירת frame ראשי
        self.main_frame = ttk.Frame(self, padding=padding)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # סגירה ב-Escape
        self.bind('<Escape>', lambda e: self.destroy())

    def _center_window(self, width: int, height: int) -> None:
        """
        מיקום החלון במרכז המסך

        :param width: רוחב החלון
        :param height: גובה החלון
        """
        self.update_idletasks()
        x = (self.winfo_screenwidth() - width) // 2
        y = (self.winfo_screenheight() - height) // 2
        self.geometry(f"+{x}+{y}")

    def _create_title_label(self, text: str) -> ttk.Label:
        """
        יצירת תווית כותרת

        :param text: טקסט הכותרת
        :return: תווית הכותרת
        """
        label = ttk.Label(self.main_frame, text=text, style='Title.TLabel')
        label.pack(pady=(0, SMALL_PADDING))
        return label

    def _create_buttons_frame(self) -> ttk.Frame:
        """
        יצירת frame לכפתורים

        :return: frame לכפתורים
        """
        frame = ttk.Frame(self.main_frame)
        frame.pack(pady=LARGE_PADDING)
        return frame

    def _show_error(self, message: str) -> None:
        """הצגת הודעת שגיאה"""
        messagebox.showerror("שגיאה", message)

    def _show_success(self, message: str) -> None:
        """הצגת הודעת הצלחה"""
        messagebox.showinfo("הצלחה", message)

    def _show_warning(self, message: str) -> None:
        """הצגת הודעת אזהרה"""
        messagebox.showwarning("אזהרה", message)

    def _confirm(self, message: str, title: str = "אישור") -> bool:
        """בקשת אישור מהמשתמש"""
        return messagebox.askyesno(title, message)


# =============================================================================
# דיאלוג ספרים - BookDialog
# =============================================================================

class BookDialog(BaseDialog):
    """דיאלוג הוספה/עריכה של ספר"""

    GENRES = [
        "מדע בדיוני", "דרמה", "רומן", "מתח", "היסטוריה",
        "ביוגרפיה", "ילדים", "פנטזיה", "מדע", "תכנות", "אחר"
    ]

    def __init__(self, parent, on_save: Callable, book: Book = None):
        """
        יצירת דיאלוג ספר

        :param parent: חלון אב
        :param on_save: פונקציה לשמירה (book, is_edit) -> bool
        :param book: ספר לעריכה (None להוספה)
        """
        self.on_save = on_save
        self.book = book
        self.is_edit = book is not None

        title = "עריכת ספר" if self.is_edit else "הוספת ספר חדש"
        super().__init__(parent, title, BOOK_DIALOG_WIDTH, BOOK_DIALOG_HEIGHT)

        self._create_widgets()

        if self.is_edit:
            self._populate_fields()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        title = "עריכת ספר" if self.is_edit else "הוספת ספר חדש"
        self._create_title_label(title)

        # שדות
        fields_frame = ttk.Frame(self.main_frame)
        fields_frame.pack(fill=tk.X)

        self.isbn_field = FormField(
            fields_frame, "ISBN (13 ספרות)",
            required=True, readonly=self.is_edit
        )
        self.isbn_field.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING)

        self.title_field = FormField(fields_frame, "שם הספר", required=True)
        self.title_field.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING)

        self.author_field = FormField(fields_frame, "מחבר", required=True)
        self.author_field.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING)

        self.genre_field = FormField(fields_frame, "ז'אנר")
        self.genre_field.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING)

        # ז'אנרים מוצעים
        genre_combo_frame = ttk.Frame(fields_frame)
        genre_combo_frame.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING)
        ttk.Label(genre_combo_frame, text="ז'אנרים מוצעים:").pack(anchor='e')
        self.genre_combo = ttk.Combobox(
            genre_combo_frame, values=self.GENRES, width=FORM_FIELD_WIDTH
        )
        self.genre_combo.pack(anchor='e')
        self.genre_combo.bind('<<ComboboxSelected>>', self._on_genre_select)

        self.year_field = FormField(fields_frame, "שנת הוצאה")
        self.year_field.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING)

        # כפתורים
        buttons_frame = self._create_buttons_frame()

        ModernButton(
            buttons_frame, text="שמירה",
            command=self._save, style='success'
        ).pack(side=tk.RIGHT, padx=BUTTON_PADDING)

        ModernButton(
            buttons_frame, text="ביטול",
            command=self.destroy, style='secondary'
        ).pack(side=tk.RIGHT, padx=BUTTON_PADDING)

    def _on_genre_select(self, event) -> None:
        """בעת בחירת ז'אנר מהקומבו"""
        self.genre_field.set(self.genre_combo.get())

    def _populate_fields(self) -> None:
        """מילוי שדות בעריכה"""
        self.isbn_field.set(self.book.isbn)
        self.title_field.set(self.book.title)
        self.author_field.set(self.book.author)
        self.genre_field.set(self.book.genre or '')
        self.year_field.set(
            str(self.book.publication_year) if self.book.publication_year else ''
        )

    def _validate_input(self) -> tuple:
        """
        ולידציה של הקלט

        :return: tuple של (תקין, נתונים או הודעת שגיאה)
        """
        isbn = clean_isbn(self.isbn_field.get())
        title = self.title_field.get()
        author = self.author_field.get()
        genre = self.genre_field.get()
        year = self.year_field.get()

        validations = [
            Validator.validate_required(isbn, "ISBN"),
            Validator.validate_isbn(isbn) if not self.is_edit else (True, ""),
            Validator.validate_required(title, "שם הספר"),
            Validator.validate_required(author, "מחבר"),
            Validator.validate_year(year)
        ]

        for valid, msg in validations:
            if not valid:
                return False, msg

        return True, {
            'isbn': isbn,
            'title': title,
            'author': author,
            'genre': genre,
            'year': int(year) if year else None
        }

    def _save(self) -> None:
        """שמירת הספר"""
        valid, result = self._validate_input()
        if not valid:
            self._show_error(result)
            return

        # יצירת/עדכון ספר
        if self.is_edit:
            self.book.title = result['title']
            self.book.author = result['author']
            self.book.genre = result['genre']
            self.book.publication_year = result['year']
            success = self.on_save(self.book, is_edit=True)
        else:
            book = Book(
                isbn=result['isbn'],
                title=result['title'],
                author=result['author'],
                genre=result['genre'],
                publication_year=result['year']
            )
            success = self.on_save(book, is_edit=False)

        if success:
            self.destroy()


# =============================================================================
# דיאלוג חברים - MemberDialog
# =============================================================================

class MemberDialog(BaseDialog):
    """דיאלוג הוספה/עריכה של חבר"""

    def __init__(self, parent, on_save: Callable, member: Member = None):
        """
        יצירת דיאלוג חבר

        :param parent: חלון אב
        :param on_save: פונקציה לשמירה (member, is_edit) -> bool
        :param member: חבר לעריכה (None להוספה)
        """
        self.on_save = on_save
        self.member = member
        self.is_edit = member is not None

        title = "עריכת חבר" if self.is_edit else "הוספת חבר חדש"
        super().__init__(parent, title, MEMBER_DIALOG_WIDTH, MEMBER_DIALOG_HEIGHT)

        self._create_widgets()

        if self.is_edit:
            self._populate_fields()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        title = "עריכת חבר" if self.is_edit else "הוספת חבר חדש"
        self._create_title_label(title)

        # שדות
        fields_frame = ttk.Frame(self.main_frame)
        fields_frame.pack(fill=tk.X)

        self.name_field = FormField(fields_frame, "שם מלא", required=True)
        self.name_field.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING_LARGE)

        self.email_field = FormField(fields_frame, "אימייל", required=True)
        self.email_field.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING_LARGE)

        self.phone_field = FormField(fields_frame, "טלפון")
        self.phone_field.pack(fill=tk.X, pady=FIELD_VERTICAL_PADDING_LARGE)

        # כפתורים
        buttons_frame = self._create_buttons_frame()

        ModernButton(
            buttons_frame, text="שמירה",
            command=self._save, style='success'
        ).pack(side=tk.RIGHT, padx=BUTTON_PADDING)

        ModernButton(
            buttons_frame, text="ביטול",
            command=self.destroy, style='secondary'
        ).pack(side=tk.RIGHT, padx=BUTTON_PADDING)

    def _populate_fields(self) -> None:
        """מילוי שדות בעריכה"""
        self.name_field.set(self.member.name)
        self.email_field.set(self.member.email)
        self.phone_field.set(self.member.phone or '')

    def _validate_input(self) -> tuple:
        """
        ולידציה של הקלט

        :return: tuple של (תקין, נתונים או הודעת שגיאה)
        """
        name = self.name_field.get()
        email = self.email_field.get()
        phone = self.phone_field.get()

        validations = [
            Validator.validate_required(name, "שם"),
            Validator.validate_email(email),
            Validator.validate_phone(phone)
        ]

        for valid, msg in validations:
            if not valid:
                return False, msg

        return True, {'name': name, 'email': email, 'phone': phone}

    def _save(self) -> None:
        """שמירת החבר"""
        valid, result = self._validate_input()
        if not valid:
            self._show_error(result)
            return

        # יצירת/עדכון חבר
        if self.is_edit:
            self.member.name = result['name']
            self.member.email = result['email']
            self.member.phone = result['phone']
            success = self.on_save(self.member, is_edit=True)
        else:
            member = Member(
                name=result['name'],
                email=result['email'],
                phone=result['phone']
            )
            success = self.on_save(member, is_edit=False)

        if success:
            self.destroy()


# =============================================================================
# דיאלוג השאלה - LoanDialog
# =============================================================================

class LoanDialog(BaseDialog):
    """דיאלוג השאלה חדשה"""

    def __init__(self, parent, available_books: list, members: list,
                 on_save: Callable):
        """
        יצירת דיאלוג השאלה

        :param parent: חלון אב
        :param available_books: רשימת ספרים זמינים
        :param members: רשימת חברים
        :param on_save: פונקציה לשמירה (isbn, member_id, days) -> bool
        """
        self.on_save = on_save
        self.book_options = {f"{b.title} ({b.isbn})": b.isbn for b in available_books}
        self.member_options = {f"{m.name} ({m.email})": m.member_id for m in members}

        super().__init__(parent, "השאלה חדשה", LOAN_DIALOG_WIDTH, LOAN_DIALOG_HEIGHT)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        self._create_title_label("השאלה חדשה")

        # בחירת ספר
        ttk.Label(self.main_frame, text="בחר ספר זמין:").pack(anchor='e', pady=(0, 5))
        self.book_var = tk.StringVar()
        book_combo = ttk.Combobox(
            self.main_frame,
            textvariable=self.book_var,
            values=list(self.book_options.keys()),
            width=COMBO_WIDTH,
            state='readonly'
        )
        book_combo.pack(fill=tk.X, pady=(0, 15))

        # בחירת חבר
        ttk.Label(self.main_frame, text="בחר חבר:").pack(anchor='e', pady=(0, 5))
        self.member_var = tk.StringVar()
        member_combo = ttk.Combobox(
            self.main_frame,
            textvariable=self.member_var,
            values=list(self.member_options.keys()),
            width=COMBO_WIDTH,
            state='readonly'
        )
        member_combo.pack(fill=tk.X, pady=(0, 15))

        # תאריך החזרה
        self._create_date_picker()

        # כפתורים
        buttons_frame = self._create_buttons_frame()

        ModernButton(
            buttons_frame, text="צור השאלה",
            command=self._save, style='success'
        ).pack(side=tk.RIGHT, padx=BUTTON_PADDING)

        ModernButton(
            buttons_frame, text="ביטול",
            command=self.destroy, style='secondary'
        ).pack(side=tk.RIGHT, padx=BUTTON_PADDING)

    def _create_date_picker(self) -> None:
        """יצירת בורר תאריך"""
        date_frame = ttk.Frame(self.main_frame)
        date_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(date_frame, text="תאריך החזרה:").pack(side=tk.RIGHT, padx=(0, 10))

        # ברירת מחדל: 14 יום מהיום (שימוש ב-date בלבד)
        default_date = date.today() + timedelta(days=DEFAULT_LOAN_DAYS)
        current_year = date.today().year

        # שדות תאריך: יום, חודש, שנה
        self.day_var = tk.StringVar(value=str(default_date.day))
        self.month_var = tk.StringVar(value=str(default_date.month))
        self.year_var = tk.StringVar(value=str(default_date.year))

        # שנה
        year_spin = ttk.Spinbox(
            date_frame,
            from_=current_year,
            to=current_year + 1,
            textvariable=self.year_var,
            width=6,
            command=self._update_days_label
        )
        year_spin.pack(side=tk.RIGHT, padx=2)
        year_spin.bind('<KeyRelease>', lambda e: self._update_days_label())

        ttk.Label(date_frame, text="/").pack(side=tk.RIGHT)

        # חודש
        month_spin = ttk.Spinbox(
            date_frame,
            from_=1,
            to=12,
            textvariable=self.month_var,
            width=4,
            command=self._update_days_label
        )
        month_spin.pack(side=tk.RIGHT, padx=2)
        month_spin.bind('<KeyRelease>', lambda e: self._update_days_label())

        ttk.Label(date_frame, text="/").pack(side=tk.RIGHT)

        # יום
        day_spin = ttk.Spinbox(
            date_frame,
            from_=1,
            to=31,
            textvariable=self.day_var,
            width=4,
            command=self._update_days_label
        )
        day_spin.pack(side=tk.RIGHT, padx=2)
        day_spin.bind('<KeyRelease>', lambda e: self._update_days_label())

        # תווית מספר ימים
        self.days_label = tk.Label(
            self.main_frame,
            text="",
            font=('Segoe UI', 11),
            fg=COLOR_SUCCESS
        )
        self.days_label.pack(anchor='e', pady=(5, 15))
        self._update_days_label()

    def _get_selected_date(self) -> Optional[date]:
        """
        קבלת התאריך שנבחר

        :return: אובייקט date או None אם לא תקין
        """
        try:
            day = int(self.day_var.get())
            month = int(self.month_var.get())
            year = int(self.year_var.get())
            return date(year, month, day)
        except (ValueError, TypeError):
            return None

    def _update_days_label(self) -> None:
        """עדכון תווית מספר הימים"""
        return_date = self._get_selected_date()
        if return_date is None:
            self.days_label.config(text="תאריך לא תקין", fg=COLOR_ERROR)
            return

        # שימוש ב-date.today() במקום datetime.now() למניעת בעיות זמן
        today = date.today()
        days = (return_date - today).days

        if days < 0:
            self.days_label.config(
                text="תאריך החזרה לא יכול להיות בעבר!",
                fg=COLOR_ERROR
            )
        elif days == 0:
            self.days_label.config(
                text="הספר יושאל להיום בלבד",
                fg=COLOR_WARNING
            )
        elif days == 1:
            self.days_label.config(
                text="הספר יושאל ליום אחד",
                fg=COLOR_SUCCESS
            )
        else:
            self.days_label.config(
                text=f"הספר יושאל ל-{days} ימים",
                fg=COLOR_SUCCESS
            )

    def _get_days(self) -> int:
        """
        חישוב מספר הימים מהתאריך שנבחר

        :return: מספר ימים או -1 אם לא תקין
        """
        return_date = self._get_selected_date()
        if return_date is None:
            return -1

        today = date.today()
        return (return_date - today).days

    def _save(self) -> None:
        """יצירת ההשאלה"""
        if not self.book_var.get() or not self.member_var.get():
            self._show_error("יש לבחור ספר וחבר")
            return

        days = self._get_days()
        if days < 0:
            self._show_error("יש לבחור תאריך החזרה תקין (בעתיד)")
            return

        book_isbn = self.book_options[self.book_var.get()]
        member_id = self.member_options[self.member_var.get()]

        if self.on_save(book_isbn, member_id, days):
            self.destroy()


# =============================================================================
# דיאלוג התחברות - LoginDialog
# =============================================================================

class LoginDialog(BaseDialog):
    """דיאלוג התחברות"""

    def __init__(self, parent, on_login: Callable):
        """
        יצירת דיאלוג התחברות

        :param parent: חלון אב
        :param on_login: פונקציה להתחברות (username, password) -> User or None
        """
        self.on_login = on_login
        self.result = None

        super().__init__(parent, "התחברות למערכת",
                         LOGIN_DIALOG_WIDTH, LOGIN_DIALOG_HEIGHT,
                         padding=LARGE_PADDING)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # =================================================================
        # לוגו קטן - מילוי אוטומטי של פרטי אדמין (לדמו בלבד!)
        # פיצ'ר זה קיים רק למטרות הדגמה ובדיקות.
        # בסביבת ייצור יש להגדיר DEBUG = False בתחילת הקובץ.
        # =================================================================
        if DEBUG:
            logo_label = tk.Label(
                self.main_frame,
                text="📚",
                font=('Segoe UI', 16),
                cursor='hand2'
            )
            logo_label.place(x=0, y=0)
            logo_label.bind('<Button-1>', lambda e: self._fill_admin_credentials())

        # כותרת
        ttk.Label(
            self.main_frame,
            text="התחברות למערכת",
            font=('Segoe UI', 18, 'bold')
        ).pack(pady=(0, LARGE_PADDING))

        # שם משתמש
        ttk.Label(self.main_frame, text="שם משתמש:").pack(anchor='e')
        self.username_var = tk.StringVar()
        username_entry = ttk.Entry(
            self.main_frame,
            textvariable=self.username_var,
            width=ENTRY_WIDTH
        )
        username_entry.pack(fill=tk.X, pady=(0, 15))
        username_entry.focus_set()

        # סיסמה
        ttk.Label(self.main_frame, text="סיסמה:").pack(anchor='e')
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(
            self.main_frame,
            textvariable=self.password_var,
            show="*",
            width=ENTRY_WIDTH
        )
        password_entry.pack(fill=tk.X, pady=(0, 25))

        # Enter לשליחה
        password_entry.bind('<Return>', lambda e: self._login())

        # כפתור התחברות
        tk.Button(
            self.main_frame,
            text="התחבר",
            command=self._login,
            font=('Segoe UI', 12),
            bg=COLOR_SUCCESS,
            fg='white',
            width=15,
            cursor='hand2'
        ).pack(pady=(0, 10))

    def _fill_admin_credentials(self) -> None:
        """
        מילוי פרטי התחברות של אדמין

        הערה: פונקציה זו קיימת למטרות דמו בלבד!
        """
        self.username_var.set("admin")
        self.password_var.set("admin123")

    def _login(self) -> None:
        """ביצוע התחברות"""
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username or not password:
            self._show_error("יש למלא שם משתמש וסיסמה")
            return

        user = self.on_login(username, password)
        if user:
            self.result = user
            self.destroy()
        else:
            self._show_error("שם משתמש או סיסמה שגויים")


# =============================================================================
# דיאלוג הרשמה - RegisterDialog
# =============================================================================

class RegisterDialog(BaseDialog):
    """דיאלוג הרשמה"""

    def __init__(self, parent, on_register: Callable, on_back_to_login: Callable):
        """
        יצירת דיאלוג הרשמה

        :param parent: חלון אב
        :param on_register: פונקציה להרשמה
        :param on_back_to_login: פונקציה לחזרה להתחברות
        """
        self.on_register = on_register
        self.on_back_to_login = on_back_to_login
        self.result = None

        super().__init__(parent, "הרשמה למערכת",
                         REGISTER_DIALOG_WIDTH, REGISTER_DIALOG_HEIGHT,
                         padding=LARGE_PADDING)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        ttk.Label(
            self.main_frame,
            text="הרשמה למערכת",
            font=('Segoe UI', 18, 'bold')
        ).pack(pady=(0, 25))

        # שם מלא
        ttk.Label(self.main_frame, text="שם מלא:").pack(anchor='e')
        self.fullname_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.fullname_var, width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # שם משתמש
        ttk.Label(self.main_frame, text="שם משתמש:").pack(anchor='e')
        self.username_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.username_var, width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # אימייל
        ttk.Label(self.main_frame, text="אימייל:").pack(anchor='e')
        self.email_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.email_var, width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # סיסמה
        ttk.Label(self.main_frame, text="סיסמה:").pack(anchor='e')
        self.password_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.password_var,
            show="*", width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # אימות סיסמה
        ttk.Label(self.main_frame, text="אימות סיסמה:").pack(anchor='e')
        self.confirm_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.confirm_var,
            show="*", width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 20))

        # כפתור הרשמה
        tk.Button(
            self.main_frame,
            text="הירשם",
            command=self._register,
            font=('Segoe UI', 12),
            bg=COLOR_PRIMARY,
            fg='white',
            width=15,
            cursor='hand2'
        ).pack(pady=(0, 10))

        # קישור לחזרה להתחברות
        back_frame = ttk.Frame(self.main_frame)
        back_frame.pack(pady=10)

        ttk.Label(back_frame, text="יש לך כבר חשבון?").pack(side=tk.RIGHT)
        login_link = tk.Label(
            back_frame,
            text="התחבר כאן",
            fg=COLOR_PRIMARY,
            cursor='hand2',
            font=('Segoe UI', 10, 'underline')
        )
        login_link.pack(side=tk.RIGHT, padx=5)
        login_link.bind('<Button-1>', lambda e: self._back_to_login())

    def _validate_input(self) -> tuple:
        """
        ולידציה של הקלט

        :return: tuple של (תקין, נתונים או הודעת שגיאה)
        """
        fullname = self.fullname_var.get().strip()
        username = self.username_var.get().strip()
        email = self.email_var.get().strip()
        password = self.password_var.get()
        confirm = self.confirm_var.get()

        if not fullname or not username or not password:
            return False, "יש למלא את כל השדות הנדרשים"

        if len(username) < 3:
            return False, "שם משתמש חייב להכיל לפחות 3 תווים"

        if len(password) < 6:
            return False, "סיסמה חייבת להכיל לפחות 6 תווים"

        if password != confirm:
            return False, "הסיסמאות אינן תואמות"

        return True, {
            'fullname': fullname,
            'username': username,
            'email': email,
            'password': password
        }

    def _register(self) -> None:
        """ביצוע הרשמה"""
        valid, result = self._validate_input()
        if not valid:
            self._show_error(result)
            return

        user = self.on_register(
            result['username'],
            result['password'],
            result['email'],
            result['fullname']
        )

        if user:
            self.result = user
            self._show_success("ההרשמה בוצעה בהצלחה!\nאתה מחובר כעת.")
            self.destroy()
        else:
            self._show_error("שם המשתמש כבר קיים במערכת")

    def _back_to_login(self) -> None:
        """חזרה להתחברות"""
        self.destroy()
        self.on_back_to_login()


# =============================================================================
# דיאלוג ניהול משתמשים - UserManagementDialog
# =============================================================================

class UserManagementDialog(BaseDialog):
    """דיאלוג ניהול משתמשים (למנהלים בלבד)"""

    def __init__(self, parent, user_service, current_user):
        """
        יצירת דיאלוג ניהול משתמשים

        :param parent: חלון אב
        :param user_service: שירות משתמשים
        :param current_user: המשתמש הנוכחי
        """
        self.user_service = user_service
        self.current_user = current_user

        super().__init__(parent, "ניהול משתמשים",
                         USER_MANAGEMENT_DIALOG_WIDTH, USER_MANAGEMENT_DIALOG_HEIGHT,
                         padding=SMALL_PADDING)

        self._create_widgets()
        self._load_users()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        ttk.Label(
            self.main_frame,
            text="ניהול משתמשים",
            font=('Segoe UI', 16, 'bold')
        ).pack(pady=(0, 15))

        # כפתורי פעולות
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Button(
            btn_frame,
            text="הוספת משתמש",
            command=self._add_user,
            font=('Segoe UI', 10),
            bg=COLOR_SUCCESS,
            fg='white',
            cursor='hand2'
        ).pack(side=tk.RIGHT, padx=5)

        tk.Button(
            btn_frame,
            text="מחיקת משתמש",
            command=self._delete_user,
            font=('Segoe UI', 10),
            bg=COLOR_ERROR,
            fg='white',
            cursor='hand2'
        ).pack(side=tk.RIGHT, padx=5)

        tk.Button(
            btn_frame,
            text="איפוס סיסמה",
            command=self._reset_password,
            font=('Segoe UI', 10),
            bg=COLOR_WARNING,
            fg='white',
            cursor='hand2'
        ).pack(side=tk.RIGHT, padx=5)

        # טבלת משתמשים
        table_frame = ttk.Frame(self.main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ('user_id', 'username', 'full_name', 'email', 'is_admin', 'created_at')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=12)

        headers = {
            'user_id': ('מזהה', 60),
            'username': ('שם משתמש', 100),
            'full_name': ('שם מלא', 150),
            'email': ('אימייל', 180),
            'is_admin': ('מנהל', 60),
            'created_at': ('נוצר', 120)
        }

        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor='center')

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # כפתור סגירה
        tk.Button(
            self.main_frame,
            text="סגור",
            command=self.destroy,
            font=('Segoe UI', 10),
            bg=COLOR_SECONDARY,
            fg='white',
            width=10
        ).pack(pady=(15, 0))

    def _load_users(self) -> None:
        """טעינת רשימת משתמשים"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        users = self.user_service.get_all_users()
        for user in users:
            self.tree.insert('', tk.END, values=(
                user.user_id,
                user.username,
                user.full_name,
                user.email,
                'כן' if user.is_admin else 'לא',
                user.created_at[:10] if user.created_at else ''
            ))

    def _add_user(self) -> None:
        """הוספת משתמש חדש"""
        AddUserDialog(self, self._on_user_added)

    def _on_user_added(self, username: str, password: str, email: str,
                       full_name: str, is_admin: bool) -> bool:
        """טיפול בהוספת משתמש"""
        success, result_code = self.user_service.create_user(
            username, password, email, full_name, is_admin, self.current_user
        )

        if success:
            self._load_users()
            self._show_success(f"המשתמש {username} נוסף בהצלחה")
            return True
        elif result_code == self.user_service.ERROR_USERNAME_EXISTS:
            self._show_error("שם המשתמש כבר קיים במערכת")
        else:
            self._show_error("אירעה שגיאה בהוספת המשתמש")
        return False

    def _delete_user(self) -> None:
        """מחיקת משתמש"""
        selection = self.tree.selection()
        if not selection:
            self._show_warning("יש לבחור משתמש למחיקה")
            return

        values = self.tree.item(selection[0])['values']
        user_id = values[0]
        username = values[1]

        if not self._confirm(f"האם אתה בטוח שברצונך למחוק את המשתמש {username}?",
                             "אישור מחיקה"):
            return

        success, result_code = self.user_service.delete_user(
            user_id, username, self.current_user
        )

        if success:
            self._load_users()
            self._show_success(f"המשתמש {username} נמחק בהצלחה")
        elif result_code == self.user_service.ERROR_CANNOT_DELETE_SELF:
            self._show_error("לא ניתן למחוק את המשתמש הנוכחי")
        else:
            self._show_error("אירעה שגיאה במחיקת המשתמש")

    def _reset_password(self) -> None:
        """איפוס סיסמה"""
        selection = self.tree.selection()
        if not selection:
            self._show_warning("יש לבחור משתמש לאיפוס סיסמה")
            return

        values = self.tree.item(selection[0])['values']
        user_id = values[0]
        username = values[1]

        ResetPasswordDialog(self, user_id, username, self._on_password_reset)

    def _on_password_reset(self, user_id: int, username: str, new_password: str) -> bool:
        """טיפול באיפוס סיסמה"""
        if self.user_service.reset_password(user_id, username, new_password, self.current_user):
            self._show_success(f"הסיסמה למשתמש {username} אופסה בהצלחה")
            return True
        return False


# =============================================================================
# דיאלוג הוספת משתמש - AddUserDialog
# =============================================================================

class AddUserDialog(BaseDialog):
    """דיאלוג הוספת משתמש"""

    def __init__(self, parent, on_save: Callable):
        """
        יצירת דיאלוג הוספת משתמש

        :param parent: חלון אב
        :param on_save: פונקציה לשמירה
        """
        self.on_save = on_save

        super().__init__(parent, "הוספת משתמש חדש",
                         ADD_USER_DIALOG_WIDTH, ADD_USER_DIALOG_HEIGHT)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        ttk.Label(
            self.main_frame,
            text="הוספת משתמש חדש",
            font=('Segoe UI', 14, 'bold')
        ).pack(pady=(0, 20))

        # שם מלא
        ttk.Label(self.main_frame, text="שם מלא:").pack(anchor='e')
        self.fullname_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.fullname_var, width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # שם משתמש
        ttk.Label(self.main_frame, text="שם משתמש:").pack(anchor='e')
        self.username_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.username_var, width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # אימייל
        ttk.Label(self.main_frame, text="אימייל:").pack(anchor='e')
        self.email_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.email_var, width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # סיסמה
        ttk.Label(self.main_frame, text="סיסמה:").pack(anchor='e')
        self.password_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.password_var,
            show="*", width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # אימות סיסמה
        ttk.Label(self.main_frame, text="אימות סיסמה:").pack(anchor='e')
        self.confirm_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.confirm_var,
            show="*", width=WIDE_ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # מנהל
        self.is_admin_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            self.main_frame,
            text="משתמש מנהל",
            variable=self.is_admin_var
        ).pack(anchor='e', pady=(5, 15))

        # כפתורים
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.pack()

        tk.Button(
            btn_frame,
            text="שמור",
            command=self._save,
            font=('Segoe UI', 10),
            bg=COLOR_SUCCESS,
            fg='white',
            width=10
        ).pack(side=tk.RIGHT, padx=5)

        tk.Button(
            btn_frame,
            text="ביטול",
            command=self.destroy,
            font=('Segoe UI', 10),
            bg=COLOR_SECONDARY,
            fg='white',
            width=10
        ).pack(side=tk.RIGHT, padx=5)

    def _validate_input(self) -> tuple:
        """
        ולידציה של הקלט

        :return: tuple של (תקין, נתונים או הודעת שגיאה)
        """
        fullname = self.fullname_var.get().strip()
        username = self.username_var.get().strip()
        email = self.email_var.get().strip()
        password = self.password_var.get()
        confirm = self.confirm_var.get()
        is_admin = self.is_admin_var.get()

        if not fullname or not username or not password:
            return False, "יש למלא את כל השדות הנדרשים"

        if len(username) < 3:
            return False, "שם משתמש חייב להכיל לפחות 3 תווים"

        if len(password) < 6:
            return False, "סיסמה חייבת להכיל לפחות 6 תווים"

        if password != confirm:
            return False, "הסיסמאות אינן תואמות"

        return True, {
            'fullname': fullname,
            'username': username,
            'email': email,
            'password': password,
            'is_admin': is_admin
        }

    def _save(self) -> None:
        """שמירת המשתמש"""
        valid, result = self._validate_input()
        if not valid:
            self._show_error(result)
            return

        if self.on_save(
            result['username'],
            result['password'],
            result['email'],
            result['fullname'],
            result['is_admin']
        ):
            self.destroy()


# =============================================================================
# דיאלוג איפוס סיסמה - ResetPasswordDialog
# =============================================================================

class ResetPasswordDialog(BaseDialog):
    """דיאלוג איפוס סיסמה"""

    def __init__(self, parent, user_id: int, username: str, on_save: Callable):
        """
        יצירת דיאלוג איפוס סיסמה

        :param parent: חלון אב
        :param user_id: מזהה המשתמש
        :param username: שם המשתמש
        :param on_save: פונקציה לשמירה
        """
        self.user_id = user_id
        self.username = username
        self.on_save = on_save

        super().__init__(parent, f"איפוס סיסמה - {username}",
                         RESET_PASSWORD_DIALOG_WIDTH, RESET_PASSWORD_DIALOG_HEIGHT)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        ttk.Label(
            self.main_frame,
            text=f"איפוס סיסמה למשתמש: {self.username}",
            font=('Segoe UI', 12, 'bold')
        ).pack(pady=(0, 20))

        # סיסמה חדשה
        ttk.Label(self.main_frame, text="סיסמה חדשה:").pack(anchor='e')
        self.password_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.password_var,
            show="*", width=ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 10))

        # אימות סיסמה
        ttk.Label(self.main_frame, text="אימות סיסמה:").pack(anchor='e')
        self.confirm_var = tk.StringVar()
        ttk.Entry(
            self.main_frame, textvariable=self.confirm_var,
            show="*", width=ENTRY_WIDTH
        ).pack(fill=tk.X, pady=(0, 20))

        # כפתורים
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.pack()

        tk.Button(
            btn_frame,
            text="שמור",
            command=self._save,
            font=('Segoe UI', 10),
            bg=COLOR_SUCCESS,
            fg='white',
            width=10
        ).pack(side=tk.RIGHT, padx=5)

        tk.Button(
            btn_frame,
            text="ביטול",
            command=self.destroy,
            font=('Segoe UI', 10),
            bg=COLOR_SECONDARY,
            fg='white',
            width=10
        ).pack(side=tk.RIGHT, padx=5)

    def _save(self) -> None:
        """שמירת הסיסמה החדשה"""
        password = self.password_var.get()
        confirm = self.confirm_var.get()

        if len(password) < 6:
            self._show_error("סיסמה חייבת להכיל לפחות 6 תווים")
            return

        if password != confirm:
            self._show_error("הסיסמאות אינן תואמות")
            return

        if self.on_save(self.user_id, self.username, password):
            self.destroy()
