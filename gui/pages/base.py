# gui/pages/base.py - מחלקת בסיס לעמודים
"""מחלקת בסיס לעמודי הממשק"""

import tkinter as tk
from tkinter import ttk
from typing import Callable

from gui.widgets import ModernButton


class BasePage(ttk.Frame):
    """מחלקת בסיס לעמודי הממשק"""

    def __init__(self, parent, app):
        """
        אתחול עמוד

        :param parent: חלון אב
        :param app: אפליקציית הספרייה
        """
        super().__init__(parent)
        self.app = app
        self.theme = app.theme
        self.pack(fill=tk.BOTH, expand=True)

    def create_header(self, title: str) -> ttk.Frame:
        """
        יצירת כותרת עמוד

        :param title: טקסט הכותרת
        :return: מסגרת הכותרת
        """
        header_frame = ttk.Frame(self)
        header_frame.pack(fill=tk.X, padx=20, pady=(20, 10))

        # כפתור חזרה
        ModernButton(
            header_frame,
            text="חזרה",
            command=self.app.show_main_menu,
            style='secondary',
            width=10
        ).pack(side=tk.LEFT)

        # כותרת
        ttk.Label(
            header_frame,
            text=title,
            style='Title.TLabel'
        ).pack(side=tk.RIGHT)

        return header_frame

    def create_toolbar(self) -> ttk.Frame:
        """
        יצירת סרגל כלים

        :return: מסגרת סרגל הכלים
        """
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, padx=20, pady=10)
        return toolbar

    def create_content(self) -> ttk.Frame:
        """
        יצירת אזור תוכן

        :return: מסגרת התוכן
        """
        content = ttk.Frame(self)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        return content

    def create_footer(self) -> ttk.Frame:
        """
        יצירת תחתית עמוד

        :return: מסגרת התחתית
        """
        footer = ttk.Frame(self)
        footer.pack(fill=tk.X, padx=20, pady=(10, 20))
        return footer

    def refresh(self) -> None:
        """רענון העמוד - לדריסה במחלקות יורשות"""
        pass
