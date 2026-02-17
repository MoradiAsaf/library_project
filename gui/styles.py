# gui/styles.py - ניהול סגנונות
"""מנהל סגנונות הממשק"""

from tkinter import ttk
from gui.theme import ThemeManager


class StyleManager:
    """מנהל סגנונות לממשק"""

    def __init__(self, theme: ThemeManager):
        """
        אתחול מנהל הסגנונות

        :param theme: מנהל ערכות הנושא
        """
        self.theme = theme
        self.style = ttk.Style()
        self.style.theme_use('clam')

    def apply(self) -> None:
        """החלת הסגנונות על הממשק"""
        colors = self.theme.colors

        # סגנון כללי
        self.style.configure('.',
                             font=('Segoe UI', 10),
                             background=colors['bg'],
                             foreground=colors['fg'])

        # סגנון Frame
        self.style.configure('TFrame',
                             background=colors['bg'])

        self.style.configure('Card.TFrame',
                             background=colors['card_bg'],
                             relief='flat')

        # סגנון Label
        self.style.configure('TLabel',
                             background=colors['bg'],
                             foreground=colors['fg'],
                             font=('Segoe UI', 10))

        self.style.configure('Header.TLabel',
                             background=colors['header_bg'],
                             foreground=colors['header_fg'],
                             font=('Segoe UI', 28, 'bold'))

        self.style.configure('Title.TLabel',
                             background=colors['bg'],
                             foreground=colors['fg'],
                             font=('Segoe UI', 18, 'bold'))

        self.style.configure('Subtitle.TLabel',
                             background=colors['bg'],
                             foreground=colors['muted'],
                             font=('Segoe UI', 11))

        self.style.configure('Card.TLabel',
                             background=colors['card_bg'],
                             foreground=colors['fg'])

        # סגנון Button
        self.style.configure('TButton',
                             font=('Segoe UI', 10),
                             padding=(15, 8))

        # סגנון Entry
        self.style.configure('TEntry',
                             fieldbackground=colors['entry_bg'],
                             foreground=colors['entry_fg'],
                             insertcolor=colors['fg'],
                             padding=8)

        # סגנון Combobox
        self.style.configure('TCombobox',
                             fieldbackground=colors['entry_bg'],
                             foreground=colors['entry_fg'],
                             padding=5)

        # סגנון Treeview
        self.style.configure('Treeview',
                             background=colors['tree_bg'],
                             foreground=colors['tree_fg'],
                             fieldbackground=colors['tree_bg'],
                             rowheight=30,
                             font=('Segoe UI', 10))

        self.style.configure('Treeview.Heading',
                             background=colors['header_bg'],
                             foreground=colors['header_fg'],
                             font=('Segoe UI', 10, 'bold'),
                             padding=8)

        self.style.map('Treeview',
                       background=[('selected', colors['tree_selected'])],
                       foreground=[('selected', '#ffffff')])

        # סגנון Notebook
        self.style.configure('TNotebook',
                             background=colors['bg'])

        self.style.configure('TNotebook.Tab',
                             background=colors['card_bg'],
                             foreground=colors['fg'],
                             padding=(20, 10),
                             font=('Segoe UI', 10))

        self.style.map('TNotebook.Tab',
                       background=[('selected', colors['accent'])],
                       foreground=[('selected', '#ffffff')])

        # סגנון Scrollbar
        self.style.configure('Vertical.TScrollbar',
                             background=colors['card_bg'],
                             troughcolor=colors['bg'],
                             arrowcolor=colors['fg'])

        # סגנון Spinbox
        self.style.configure('TSpinbox',
                             fieldbackground=colors['entry_bg'],
                             foreground=colors['entry_fg'],
                             padding=5)
