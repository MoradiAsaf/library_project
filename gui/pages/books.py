# gui/pages/books.py - עמוד ניהול ספרים
"""עמוד ניהול ספרים"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from gui.pages.base import BasePage
from gui.widgets import ModernButton, SearchBar, FilterCombo
from gui.dialogs import BookDialog
from utils import FileExporter, format_date_hebrew


class BooksPage(BasePage):
    """עמוד ניהול ספרים"""

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._create_widgets()
        self.refresh()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        self.create_header("ניהול ספרים")

        # סרגל כלים
        toolbar = self.create_toolbar()
        self._create_toolbar_content(toolbar)

        # תוכן - טבלה
        content = self.create_content()
        self._create_table(content)

        # תחתית - כפתורי פעולה
        footer = self.create_footer()
        self._create_action_buttons(footer)

    def _create_toolbar_content(self, toolbar) -> None:
        """יצירת תוכן סרגל הכלים"""
        # חיפוש
        self.search_bar = SearchBar(toolbar, on_search=self._filter)
        self.search_bar.pack(side=tk.RIGHT)

        # סינון ז'אנר
        genres = ["הכל"] + self.app.book_repo.get_all_genres()
        self.genre_filter = FilterCombo(
            toolbar,
            label="ז'אנר",
            values=genres,
            on_change=lambda v: self._filter()
        )
        self.genre_filter.pack(side=tk.RIGHT, padx=20)

        # סינון סטטוס
        self.status_filter = FilterCombo(
            toolbar,
            label="סטטוס",
            values=["הכל", "זמין", "מושאל"],
            on_change=lambda v: self._filter()
        )
        self.status_filter.pack(side=tk.RIGHT, padx=20)

    def _create_table(self, parent) -> None:
        """יצירת הטבלה"""
        # מסגרת לטבלה
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True)

        # הגדרת עמודות
        columns = ('isbn', 'title', 'author', 'genre', 'year', 'status')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings')

        # כותרות
        headers = {
            'isbn': ('ISBN', 130),
            'title': ('שם הספר', 220),
            'author': ('מחבר', 150),
            'genre': ("ז'אנר", 100),
            'year': ('שנה', 70),
            'status': ('סטטוס', 80)
        }

        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor='center' if col != 'title' else 'e')

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # תגיות לצבעים
        self.tree.tag_configure('borrowed', foreground='#e67e22')

    def _create_action_buttons(self, parent) -> None:
        """יצירת כפתורי פעולה"""
        ModernButton(parent, text="הוספת ספר", command=self._add_book,
                     style='success').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="עריכת ספר", command=self._edit_book,
                     style='primary').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="מחיקת ספר", command=self._delete_book,
                     style='danger').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="ייצוא ל-CSV", command=self._export,
                     style='secondary').pack(side=tk.LEFT, padx=5)

    def refresh(self) -> None:
        """רענון הטבלה"""
        self._load_books()

    def _load_books(self) -> None:
        """טעינת ספרים לטבלה"""
        # ניקוי
        for item in self.tree.get_children():
            self.tree.delete(item)

        # טעינה
        books = self.app.book_repo.get_all()
        for book in books:
            tags = ('borrowed',) if book.status == 'borrowed' else ()
            self.tree.insert('', tk.END, values=(
                book.isbn,
                book.title,
                book.author,
                book.genre or '',
                book.publication_year or '',
                book.get_status_hebrew()
            ), tags=tags)

    def _filter(self, query: str = None) -> None:
        """סינון ספרים"""
        # ניקוי
        for item in self.tree.get_children():
            self.tree.delete(item)

        search_query = self.search_bar.get().lower()
        genre_filter = self.genre_filter.get()
        status_filter = self.status_filter.get()

        books = self.app.book_repo.get_all()

        for book in books:
            # סינון חיפוש
            if search_query:
                if not (search_query in book.title.lower() or
                        search_query in book.author.lower() or
                        search_query in book.isbn.lower()):
                    continue

            # סינון ז'אנר
            if genre_filter != "הכל" and book.genre != genre_filter:
                continue

            # סינון סטטוס
            if status_filter == "זמין" and book.status != "available":
                continue
            if status_filter == "מושאל" and book.status != "borrowed":
                continue

            tags = ('borrowed',) if book.status == 'borrowed' else ()
            self.tree.insert('', tk.END, values=(
                book.isbn,
                book.title,
                book.author,
                book.genre or '',
                book.publication_year or '',
                book.get_status_hebrew()
            ), tags=tags)

    def _add_book(self) -> None:
        """הוספת ספר"""
        BookDialog(self, on_save=self._save_book)

    def _edit_book(self) -> None:
        """עריכת ספר"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("שגיאה", "יש לבחור ספר לעריכה")
            return

        isbn = self.tree.item(selected[0])['values'][0]
        book = self.app.book_repo.get(isbn)

        if book:
            BookDialog(self, on_save=self._save_book, book=book)

    def _save_book(self, book, is_edit: bool) -> bool:
        """שמירת ספר"""
        if is_edit:
            if self.app.book_repo.update(book):
                self.app.log_action("עריכת ספר", f"נערך ספר: {book.title} (ISBN: {book.isbn})")
                messagebox.showinfo("הצלחה", "הספר עודכן בהצלחה!")
                self.refresh()
                return True
            else:
                messagebox.showerror("שגיאה", "שגיאה בעדכון הספר")
                return False
        else:
            if self.app.book_repo.add(book):
                self.app.log_action("הוספת ספר", f"נוסף ספר: {book.title} (ISBN: {book.isbn})")
                messagebox.showinfo("הצלחה", "הספר נוסף בהצלחה!")
                self.refresh()
                return True
            else:
                messagebox.showerror("שגיאה", "ספר עם ISBN זה כבר קיים במערכת")
                return False

    def _delete_book(self) -> None:
        """מחיקת ספר"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("שגיאה", "יש לבחור ספר למחיקה")
            return

        item = self.tree.item(selected[0])['values']
        isbn, title, status = item[0], item[1], item[5]

        if status == "מושאל":
            messagebox.showerror("שגיאה", "לא ניתן למחוק ספר מושאל")
            return

        if messagebox.askyesno("אישור מחיקה", f"האם למחוק את הספר '{title}'?"):
            if self.app.book_repo.delete(isbn):
                self.app.log_action("מחיקת ספר", f"נמחק ספר: {title} (ISBN: {isbn})")
                messagebox.showinfo("הצלחה", "הספר נמחק בהצלחה!")
                self.refresh()
            else:
                messagebox.showerror("שגיאה", "שגיאה במחיקת הספר")

    def _export(self) -> None:
        """ייצוא ל-CSV"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="books_export.csv"
        )
        if filepath:
            books = self.app.book_repo.get_all()
            success, message = FileExporter.export_books_to_csv(books, filepath)
            if success:
                messagebox.showinfo("הצלחה", message)
            else:
                messagebox.showerror("שגיאה", message)
