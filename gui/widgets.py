# gui/widgets.py - ווידג'טים מותאמים אישית
"""ווידג'טים מותאמים אישית לממשק"""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional


class ModernButton(tk.Button):
    """כפתור מעוצב מודרני"""

    def __init__(self, parent, text: str, command: Callable = None,
                 style: str = 'primary', width: int = None, **kwargs):
        """
        יצירת כפתור מודרני

        :param parent: חלון אב
        :param text: טקסט הכפתור
        :param command: פונקציה להפעלה בלחיצה
        :param style: סגנון (primary/success/warning/danger)
        :param width: רוחב
        """
        colors = {
            'primary': ('#3498db', '#2980b9'),
            'success': ('#27ae60', '#1e8449'),
            'warning': ('#f39c12', '#d68910'),
            'danger': ('#e74c3c', '#c0392b'),
            'secondary': ('#95a5a6', '#7f8c8d')
        }

        bg, active_bg = colors.get(style, colors['primary'])

        super().__init__(
            parent,
            text=text,
            command=command,
            font=('Segoe UI', 11),
            fg='white',
            bg=bg,
            activebackground=active_bg,
            activeforeground='white',
            relief='flat',
            cursor='hand2',
            padx=20,
            pady=10,
            **kwargs
        )

        if width:
            self.configure(width=width)

        # אפקט hover
        self.default_bg = bg
        self.hover_bg = active_bg
        self.bind('<Enter>', self._on_enter)
        self.bind('<Leave>', self._on_leave)

    def _on_enter(self, event):
        self.configure(bg=self.hover_bg)

    def _on_leave(self, event):
        self.configure(bg=self.default_bg)


class StatCard(tk.Frame):
    """כרטיס סטטיסטיקה"""

    def __init__(self, parent, title: str, value: str, color: str = '#3498db'):
        """
        יצירת כרטיס סטטיסטיקה

        :param parent: חלון אב
        :param title: כותרת
        :param value: ערך
        :param color: צבע
        """
        super().__init__(parent, bg=color, padx=25, pady=20)

        # ערך
        self.value_label = tk.Label(
            self,
            text=str(value),
            font=('Segoe UI', 32, 'bold'),
            fg='white',
            bg=color
        )
        self.value_label.pack()

        # כותרת
        self.title_label = tk.Label(
            self,
            text=title,
            font=('Segoe UI', 11),
            fg='white',
            bg=color
        )
        self.title_label.pack()

    def update_value(self, value: str) -> None:
        """עדכון הערך"""
        self.value_label.configure(text=str(value))


class SearchBar(ttk.Frame):
    """שורת חיפוש"""

    def __init__(self, parent, placeholder: str = "חיפוש...",
                 on_search: Callable = None):
        """
        יצירת שורת חיפוש

        :param parent: חלון אב
        :param placeholder: טקסט מחזיק מקום
        :param on_search: פונקציה להפעלה בחיפוש
        """
        super().__init__(parent)

        self.search_var = tk.StringVar()
        self.on_search = on_search

        # תווית
        ttk.Label(self, text="חיפוש:").pack(side=tk.RIGHT, padx=(0, 10))

        # שדה חיפוש
        self.entry = ttk.Entry(self, textvariable=self.search_var, width=30)
        self.entry.pack(side=tk.RIGHT, padx=5)

        # קישור אירוע
        if on_search:
            self.entry.bind('<KeyRelease>', lambda e: on_search(self.get()))

    def get(self) -> str:
        """קבלת ערך החיפוש"""
        return self.search_var.get()

    def clear(self) -> None:
        """ניקוי החיפוש"""
        self.search_var.set("")


class FilterCombo(ttk.Frame):
    """קומבו סינון"""

    def __init__(self, parent, label: str, values: list,
                 on_change: Callable = None, default: str = None):
        """
        יצירת קומבו סינון

        :param parent: חלון אב
        :param label: תווית
        :param values: ערכים
        :param on_change: פונקציה להפעלה בשינוי
        :param default: ערך ברירת מחדל
        """
        super().__init__(parent)

        self.var = tk.StringVar(value=default or values[0] if values else "")
        self.on_change = on_change

        # תווית
        ttk.Label(self, text=f"{label}:").pack(side=tk.RIGHT, padx=(0, 5))

        # קומבו
        self.combo = ttk.Combobox(
            self,
            textvariable=self.var,
            values=values,
            width=15,
            state='readonly'
        )
        self.combo.pack(side=tk.RIGHT, padx=5)

        # קישור אירוע
        if on_change:
            self.combo.bind('<<ComboboxSelected>>', lambda e: on_change(self.get()))

    def get(self) -> str:
        """קבלת הערך הנבחר"""
        return self.var.get()

    def set_values(self, values: list) -> None:
        """עדכון הערכים"""
        self.combo.configure(values=values)


class FormField(ttk.Frame):
    """שדה טופס"""

    def __init__(self, parent, label: str, required: bool = False,
                 readonly: bool = False, width: int = 30):
        """
        יצירת שדה טופס

        :param parent: חלון אב
        :param label: תווית
        :param required: האם חובה
        :param readonly: האם קריאה בלבד
        :param width: רוחב
        """
        super().__init__(parent)

        # תווית
        label_text = f"{label}:" if not required else f"{label}: *"
        ttk.Label(self, text=label_text).pack(anchor='e', pady=(0, 3))

        # שדה קלט
        self.var = tk.StringVar()
        state = 'readonly' if readonly else 'normal'
        self.entry = ttk.Entry(self, textvariable=self.var, width=width, state=state)
        self.entry.pack(fill=tk.X)

    def get(self) -> str:
        """קבלת הערך"""
        return self.var.get().strip()

    def set(self, value: str) -> None:
        """הגדרת הערך"""
        self.var.set(value)

    def clear(self) -> None:
        """ניקוי השדה"""
        self.var.set("")

    def focus(self) -> None:
        """מיקוד על השדה"""
        self.entry.focus()
