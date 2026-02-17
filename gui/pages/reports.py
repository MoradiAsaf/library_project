# gui/pages/reports.py - עמוד דוחות וסטטיסטיקות
"""עמוד דוחות וסטטיסטיקות"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from gui.pages.base import BasePage
from gui.widgets import ModernButton, StatCard
from utils import FileExporter

# ניסיון לייבא matplotlib
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class ReportsPage(BasePage):
    """עמוד דוחות וסטטיסטיקות"""

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._create_widgets()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        self.create_header("דוחות וסטטיסטיקות")

        # תוכן - Notebook לטאבים
        content = self.create_content()
        self._create_notebook(content)

        # תחתית
        footer = self.create_footer()
        ModernButton(footer, text="ייצוא דוח לקובץ טקסט", command=self._export_report,
                     style='secondary').pack(side=tk.RIGHT, padx=5)

    def _create_notebook(self, parent) -> None:
        """יצירת הטאבים"""
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True)

        # טאב סיכום כללי
        summary_frame = ttk.Frame(notebook, padding=20)
        notebook.add(summary_frame, text='סיכום כללי')
        self._create_summary_tab(summary_frame)

        # טאב ספרים פופולריים
        popular_frame = ttk.Frame(notebook, padding=20)
        notebook.add(popular_frame, text='ספרים פופולריים')
        self._create_popular_books_tab(popular_frame)

        # טאב חברים פעילים
        members_frame = ttk.Frame(notebook, padding=20)
        notebook.add(members_frame, text='חברים פעילים')
        self._create_active_members_tab(members_frame)

        # טאב גרפים (אם זמין)
        if MATPLOTLIB_AVAILABLE:
            charts_frame = ttk.Frame(notebook, padding=20)
            notebook.add(charts_frame, text='גרפים')
            self._create_charts_tab(charts_frame)

    def _create_summary_tab(self, parent) -> None:
        """טאב סיכום כללי"""
        stats = self.app.stats_repo.get_all()

        # מסגרת לכרטיסים
        cards_frame = ttk.Frame(parent)
        cards_frame.pack(expand=True)

        stats_data = [
            ("מספר ספרים כולל", stats['total_books'], '#3498db'),
            ("ספרים זמינים", stats['available_books'], '#27ae60'),
            ("ספרים מושאלים", stats['borrowed_books'], '#f39c12'),
            ("מספר חברים", stats['total_members'], '#9b59b6'),
            ("השאלות פעילות", stats['active_loans'], '#17a2b8'),
            ("השאלות באיחור", stats['overdue_loans'], '#e74c3c'),
            ("סה\"כ השאלות", stats['total_loans'], '#7f8c8d'),
        ]

        for i, (title, value, color) in enumerate(stats_data):
            row = i // 4
            col = i % 4

            card = StatCard(cards_frame, title, value, color)
            card.grid(row=row, column=col, padx=15, pady=15)

    def _create_popular_books_tab(self, parent) -> None:
        """טאב ספרים פופולריים"""
        popular_books = self.app.loan_repo.get_popular_books(10)

        columns = ('rank', 'title', 'author', 'loans')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)

        tree.heading('rank', text='דירוג')
        tree.heading('title', text='שם הספר')
        tree.heading('author', text='מחבר')
        tree.heading('loans', text='מספר השאלות')

        tree.column('rank', width=60, anchor='center')
        tree.column('title', width=250, anchor='e')
        tree.column('author', width=150, anchor='e')
        tree.column('loans', width=120, anchor='center')

        for i, (title, author, loan_count) in enumerate(popular_books, 1):
            tree.insert('', tk.END, values=(i, title, author, loan_count))

        tree.pack(fill=tk.BOTH, expand=True)

    def _create_active_members_tab(self, parent) -> None:
        """טאב חברים פעילים"""
        active_members = self.app.member_repo.get_most_active_members(10)

        columns = ('rank', 'name', 'email', 'loans')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=15)

        tree.heading('rank', text='דירוג')
        tree.heading('name', text='שם')
        tree.heading('email', text='אימייל')
        tree.heading('loans', text='מספר השאלות')

        tree.column('rank', width=60, anchor='center')
        tree.column('name', width=150, anchor='e')
        tree.column('email', width=200, anchor='w')
        tree.column('loans', width=120, anchor='center')

        for i, (name, email, loan_count) in enumerate(active_members, 1):
            tree.insert('', tk.END, values=(i, name, email, loan_count))

        tree.pack(fill=tk.BOTH, expand=True)

    def _create_charts_tab(self, parent) -> None:
        """טאב גרפים"""
        if not MATPLOTLIB_AVAILABLE:
            ttk.Label(parent, text="matplotlib לא מותקן. התקן עם: pip install matplotlib").pack()
            return

        # הגדרת סגנון
        plt.style.use('seaborn-v0_8-whitegrid')

        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        fig.patch.set_facecolor('#f5f6fa')

        # גרף 1: ספרים לפי ז'אנר
        genre_data = self.app.book_repo.get_count_by_genre()
        if genre_data:
            genres = [row[0] for row in genre_data]
            counts = [row[1] for row in genre_data]
            colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6',
                      '#1abc9c', '#34495e', '#e67e22'][:len(genres)]

            axes[0].pie(counts, labels=genres, autopct='%1.1f%%', colors=colors,
                        startangle=90, explode=[0.02] * len(genres))
            axes[0].set_title('התפלגות ספרים לפי ז\'אנר', fontsize=14, fontweight='bold')
        else:
            axes[0].text(0.5, 0.5, 'אין נתונים', ha='center', va='center', fontsize=14)
            axes[0].set_title('התפלגות ספרים לפי ז\'אנר', fontsize=14)

        # גרף 2: השאלות לפי חודש
        monthly_data = self.app.loan_repo.get_by_month()
        if monthly_data:
            months = [row[0] for row in monthly_data][::-1]
            counts = [row[1] for row in monthly_data][::-1]

            bars = axes[1].bar(months, counts, color='#3498db', edgecolor='white', linewidth=1)
            axes[1].set_title('השאלות לפי חודש', fontsize=14, fontweight='bold')
            axes[1].tick_params(axis='x', rotation=45)
            axes[1].set_ylabel('מספר השאלות')

            # הוספת ערכים מעל העמודות
            for bar, count in zip(bars, counts):
                axes[1].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                             str(count), ha='center', va='bottom', fontsize=10)
        else:
            axes[1].text(0.5, 0.5, 'אין נתונים', ha='center', va='center', fontsize=14)
            axes[1].set_title('השאלות לפי חודש', fontsize=14)

        plt.tight_layout(pad=3.0)

        # הצגת הגרף ב-Tkinter
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _export_report(self) -> None:
        """ייצוא דוח לקובץ טקסט"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
            initialfile="library_report.txt"
        )
        if filepath:
            stats = self.app.stats_repo.get_all()
            stats['popular_books'] = self.app.loan_repo.get_popular_books(5)
            stats['active_members'] = self.app.member_repo.get_most_active_members(5)

            success, message = FileExporter.export_report_to_txt(stats, filepath)
            if success:
                self.app.log_action("הפקת דוח", f"דוח יוצא לקובץ: {filepath}")
                messagebox.showinfo("הצלחה", message)
            else:
                messagebox.showerror("שגיאה", message)
