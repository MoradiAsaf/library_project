# gui/pages/welcome.py - עמוד ברוכים הבאים
"""עמוד ברוכים הבאים לאורחים"""

import tkinter as tk
from tkinter import ttk

from gui.widgets import ModernButton


class WelcomePage(ttk.Frame):
    """עמוד ברוכים הבאים - מוצג לפני התחברות"""

    def __init__(self, parent, app):
        """
        אתחול עמוד ברוכים הבאים

        :param parent: חלון אב
        :param app: אפליקציית הספרייה
        """
        super().__init__(parent)
        self.app = app
        self.theme = app.theme
        self.pack(fill=tk.BOTH, expand=True)

        self._create_widgets()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        colors = self.theme.colors

        # כותרת עליונה
        header_frame = tk.Frame(self, bg=colors['header_bg'], height=150)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        # כותרת ראשית
        tk.Label(
            header_frame,
            text="ברוכים הבאים לספרייה",
            font=('Segoe UI', 32, 'bold'),
            fg=colors['header_fg'],
            bg=colors['header_bg']
        ).pack(expand=True)

        # תוכן מרכזי
        content_frame = ttk.Frame(self)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=40)

        # תיאור המערכת
        description_frame = ttk.Frame(content_frame)
        description_frame.pack(pady=(0, 30))

        ttk.Label(
            description_frame,
            text="מערכת ניהול ספרייה אישית",
            font=('Segoe UI', 20)
        ).pack()

        ttk.Label(
            description_frame,
            text="נהל את אוסף הספרים שלך, עקוב אחר השאלות וצפה בסטטיסטיקות",
            font=('Segoe UI', 12)
        ).pack(pady=10)

        # כפתורי פעולה
        buttons_frame = ttk.Frame(content_frame)
        buttons_frame.pack(pady=30)

        # כפתור התחברות
        tk.Button(
            buttons_frame,
            text="התחברות",
            command=self.app.show_login,
            font=('Segoe UI', 14, 'bold'),
            bg='#27ae60',
            fg='white',
            width=15,
            height=2,
            cursor='hand2',
            relief='flat'
        ).pack(pady=10)

        # קו הפרדה
        separator = ttk.Separator(content_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=30)

        # אזור צפייה בספרים כאורח
        guest_frame = ttk.Frame(content_frame)
        guest_frame.pack(pady=20)

        ttk.Label(
            guest_frame,
            text="או צפה בקטלוג הספרים כאורח:",
            font=('Segoe UI', 12)
        ).pack()

        tk.Button(
            guest_frame,
            text="צפייה בספרים",
            command=self.app.show_guest_books,
            font=('Segoe UI', 12),
            bg='#95a5a6',
            fg='white',
            width=15,
            cursor='hand2',
            relief='flat'
        ).pack(pady=15)

        # תחתית - מידע
        footer_frame = ttk.Frame(content_frame)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X)

        # כפתור מצב כהה/בהיר
        ModernButton(
            footer_frame,
            text=self.theme.get_toggle_text(),
            command=self._toggle_theme,
            style='secondary'
        ).pack(side=tk.LEFT)

        # מידע על מנהל ברירת מחדל
        info_label = tk.Label(
            footer_frame,
            text="מנהל ברירת מחדל: admin / admin123",
            font=('Segoe UI', 9),
            fg='#7f8c8d'
        )
        info_label.pack(side=tk.RIGHT)

    def _toggle_theme(self) -> None:
        """החלפת ערכת נושא"""
        self.app.toggle_theme()
