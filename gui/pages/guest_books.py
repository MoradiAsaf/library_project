# gui/pages/guest_books.py - עמוד צפייה בספרים לאורחים
"""עמוד צפייה בספרים לאורחים (ללא התחברות)"""

import tkinter as tk
from tkinter import ttk

from gui.widgets import ModernButton, SearchBar
from utils import format_date_hebrew


class GuestBooksPage(ttk.Frame):
    """עמוד צפייה בספרים לאורחים"""

    def __init__(self, parent, app):
        """
        אתחול עמוד הספרים לאורחים

        :param parent: חלון אב
        :param app: אפליקציית הספרייה
        """
        super().__init__(parent)
        self.app = app
        self.theme = app.theme
        self.pack(fill=tk.BOTH, expand=True)

        self._create_widgets()
        self._load_books()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        colors = self.theme.colors

        # כותרת עליונה
        header_frame = tk.Frame(self, bg=colors['header_bg'], height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        # כותרת וכפתור חזרה
        header_content = tk.Frame(header_frame, bg=colors['header_bg'])
        header_content.pack(fill=tk.BOTH, expand=True, padx=20)

        tk.Label(
            header_content,
            text="קטלוג הספרים",
            font=('Segoe UI', 22, 'bold'),
            fg=colors['header_fg'],
            bg=colors['header_bg']
        ).pack(side=tk.RIGHT, pady=20)

        # כפתור חזרה
        back_btn = tk.Button(
            header_content,
            text="← חזרה",
            command=self.app.show_welcome,
            font=('Segoe UI', 11),
            bg=colors['header_bg'],
            fg=colors['header_fg'],
            relief='flat',
            cursor='hand2'
        )
        back_btn.pack(side=tk.LEFT, pady=20)

        # סרגל כלים
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=20, pady=10)

        self.search_bar = SearchBar(toolbar, on_search=self._filter)
        self.search_bar.pack(side=tk.RIGHT)

        ttk.Label(
            toolbar,
            text="מצב צפייה בלבד - התחבר כדי לבצע פעולות",
            font=('Segoe UI', 10),
            foreground='#7f8c8d'
        ).pack(side=tk.LEFT)

        # תוכן - טבלה
        content = ttk.Frame(self)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        self._create_table(content)

        # תחתית - סטטיסטיקות
        footer = ttk.Frame(self)
        footer.pack(fill=tk.X, padx=20, pady=10)

        self.stats_label = ttk.Label(footer, font=('Segoe UI', 10))
        self.stats_label.pack(side=tk.RIGHT)

        # כפתור התחברות
        tk.Button(
            footer,
            text="התחבר לניהול מלא",
            command=self.app.show_login,
            font=('Segoe UI', 10),
            bg='#27ae60',
            fg='white',
            cursor='hand2'
        ).pack(side=tk.LEFT)

    def _create_table(self, parent) -> None:
        """יצירת הטבלה"""
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ('isbn', 'title', 'author', 'genre', 'year', 'status')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings')

        headers = {
            'isbn': ('ISBN', 120),
            'title': ('שם הספר', 200),
            'author': ('מחבר', 150),
            'genre': ("ז'אנר", 100),
            'year': ('שנה', 70),
            'status': ('סטטוס', 80)
        }

        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            anchor = 'e' if col in ('title', 'author') else 'center'
            self.tree.column(col, width=width, anchor=anchor)

        # צבעים לסטטוס
        self.tree.tag_configure('available', foreground='#27ae60')
        self.tree.tag_configure('borrowed', foreground='#e74c3c')

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _load_books(self) -> None:
        """טעינת ספרים"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        books = self.app.book_repo.get_all()
        available_count = 0

        for book in books:
            status_text = "זמין" if book.status == 'available' else "מושאל"
            tags = ('available',) if book.status == 'available' else ('borrowed',)

            if book.status == 'available':
                available_count += 1

            self.tree.insert('', tk.END, values=(
                book.isbn,
                book.title,
                book.author,
                book.genre or '',
                book.publication_year or '',
                status_text
            ), tags=tags)

        # עדכון סטטיסטיקות
        total = len(books)
        self.stats_label.config(
            text=f"סה\"כ: {total} ספרים | זמינים: {available_count} | מושאלים: {total - available_count}"
        )

    def _filter(self, query: str) -> None:
        """סינון ספרים"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        query = query.lower()
        books = self.app.book_repo.get_all()

        for book in books:
            if query and not (query in book.title.lower() or
                              query in book.author.lower() or
                              query in book.isbn.lower()):
                continue

            status_text = "זמין" if book.status == 'available' else "מושאל"
            tags = ('available',) if book.status == 'available' else ('borrowed',)

            self.tree.insert('', tk.END, values=(
                book.isbn,
                book.title,
                book.author,
                book.genre or '',
                book.publication_year or '',
                status_text
            ), tags=tags)
