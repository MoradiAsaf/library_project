# gui/pages/loans.py - עמוד ניהול השאלות
"""עמוד ניהול השאלות"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta

from gui.pages.base import BasePage
from gui.widgets import ModernButton, FilterCombo
from gui.dialogs import LoanDialog
from utils import FileExporter, format_date_hebrew
from models import Loan


class LoansPage(BasePage):
    """עמוד ניהול השאלות"""

    def __init__(self, parent, app):
        super().__init__(parent, app)
        # עדכון סטטוס איחורים
        self.app.loan_repo.update_overdue_status()
        self._create_widgets()
        self.refresh()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        self.create_header("ניהול השאלות")

        # סרגל כלים
        toolbar = self.create_toolbar()
        self.status_filter = FilterCombo(
            toolbar,
            label="הצג",
            values=["פעילות", "באיחור", "הוחזרו", "הכל"],
            on_change=lambda v: self.refresh()
        )
        self.status_filter.pack(side=tk.RIGHT)

        # תוכן - טבלה
        content = self.create_content()
        self._create_table(content)

        # תחתית - כפתורי פעולה
        footer = self.create_footer()
        self._create_action_buttons(footer)

    def _create_table(self, parent) -> None:
        """יצירת הטבלה"""
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ('id', 'book', 'member', 'loan_date', 'return_date', 'status')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings')

        headers = {
            'id': ('מזהה', 60),
            'book': ('ספר', 200),
            'member': ('חבר', 150),
            'loan_date': ('תאריך השאלה', 100),
            'return_date': ('תאריך החזרה', 100),
            'status': ('סטטוס', 80)
        }

        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            anchor = 'e' if col in ('book', 'member') else 'center'
            self.tree.column(col, width=width, anchor=anchor)

        self.tree.tag_configure('overdue', foreground='#e74c3c')
        self.tree.tag_configure('returned', foreground='#95a5a6')

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_action_buttons(self, parent) -> None:
        """יצירת כפתורי פעולה"""
        ModernButton(parent, text="השאלה חדשה", command=self._new_loan,
                     style='success').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="החזרת ספר", command=self._return_book,
                     style='primary').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="הצגת קנסות", command=self._show_fines,
                     style='warning').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="ייצוא ל-CSV", command=self._export,
                     style='secondary').pack(side=tk.LEFT, padx=5)

    def refresh(self) -> None:
        """רענון הטבלה"""
        self._load_loans()

    def _load_loans(self) -> None:
        """טעינת השאלות"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        filter_value = self.status_filter.get()
        loan_details = self.app.loan_repo.get_details()
        today = datetime.now().strftime("%Y-%m-%d")

        for row in loan_details:
            loan_id, book_title, isbn, member_name, member_id, loan_date, return_date, actual_return, status = row

            # חישוב סטטוס מעודכן
            if status == 'active' and return_date < today:
                status_text = 'באיחור'
                status = 'overdue'
            else:
                status_map = {'active': 'פעיל', 'returned': 'הוחזר', 'overdue': 'באיחור'}
                status_text = status_map.get(status, status)

            # סינון
            if filter_value == "פעילות" and status not in ('active', 'overdue'):
                continue
            if filter_value == "באיחור" and status != 'overdue':
                continue
            if filter_value == "הוחזרו" and status != 'returned':
                continue

            # תגיות
            if status == 'overdue':
                tags = ('overdue',)
            elif status == 'returned':
                tags = ('returned',)
            else:
                tags = ()

            self.tree.insert('', tk.END, values=(
                loan_id,
                book_title,
                member_name,
                format_date_hebrew(loan_date),
                format_date_hebrew(return_date),
                status_text
            ), tags=tags)

    def _new_loan(self) -> None:
        """השאלה חדשה"""
        available_books = self.app.book_repo.get_by_status('available')
        # רק חברים פעילים יכולים לבצע השאלות
        members = self.app.member_repo.get_all(include_inactive=False)

        if not available_books:
            messagebox.showwarning("שגיאה", "אין ספרים זמינים להשאלה")
            return

        if not members:
            messagebox.showwarning("שגיאה", "אין חברים פעילים רשומים במערכת")
            return

        LoanDialog(self, available_books, members, on_save=self._save_loan)

    def _save_loan(self, book_isbn: str, member_id: int, days: int) -> bool:
        """שמירת השאלה"""
        loan = Loan(
            book_isbn=book_isbn,
            member_id=member_id,
            return_date=(datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
        )

        # קבלת פרטים לתיעוד
        book = self.app.book_repo.get(book_isbn)
        member = self.app.member_repo.get(member_id)

        loan_id = self.app.loan_repo.add(loan)
        if loan_id:
            book_title = book.title if book else book_isbn
            member_name = member.name if member else str(member_id)
            self.app.log_action("השאלה חדשה", f"ספר: {book_title} הושאל ל: {member_name}")
            messagebox.showinfo("הצלחה", f"ההשאלה נוצרה בהצלחה! מזהה: {loan_id}")
            self.refresh()
            return True
        else:
            messagebox.showerror("שגיאה", "שגיאה ביצירת ההשאלה")
            return False

    def _return_book(self) -> None:
        """החזרת ספר"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("שגיאה", "יש לבחור השאלה להחזרה")
            return

        item = self.tree.item(selected[0])['values']
        loan_id, book_title, status = item[0], item[1], item[5]

        if status == 'הוחזר':
            messagebox.showinfo("מידע", "הספר כבר הוחזר")
            return

        # חישוב קנס
        loan = self.app.loan_repo.get(loan_id)
        fine = loan.calculate_fine() if loan else 0

        message = f"האם להחזיר את הספר '{book_title}'?"
        if fine > 0:
            message += f"\n\nקנס איחור: {fine:.2f} ש\"ח"

        if messagebox.askyesno("אישור החזרה", message):
            success, fine_amount = self.app.loan_repo.return_book(loan_id)
            if success:
                if fine_amount > 0:
                    self.app.log_action("החזרת ספר", f"ספר: {book_title} הוחזר עם קנס ₪{fine_amount:.2f}")
                    messagebox.showinfo(
                        "הצלחה",
                        f"הספר הוחזר בהצלחה!\n\n"
                        f"קנס של ₪{fine_amount:.2f} נוסף לחוב החבר."
                    )
                else:
                    self.app.log_action("החזרת ספר", f"ספר: {book_title} הוחזר")
                    messagebox.showinfo("הצלחה", "הספר הוחזר בהצלחה!")
                self.refresh()
            else:
                messagebox.showerror("שגיאה", "שגיאה בהחזרת הספר")

    def _show_fines(self) -> None:
        """הצגת קנסות"""
        fines = self.app.loan_repo.get_fines()

        dialog = tk.Toplevel(self)
        dialog.title("קנסות איחור")
        dialog.geometry("650x450")
        dialog.transient(self)

        frame = ttk.Frame(dialog, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="רשימת קנסות להשאלות באיחור",
                  style='Title.TLabel').pack(pady=10)

        columns = ('id', 'book', 'member', 'return_date', 'days', 'fine')
        tree = ttk.Treeview(frame, columns=columns, show='headings', height=12)

        tree.heading('id', text='מזהה')
        tree.heading('book', text='ספר')
        tree.heading('member', text='חבר')
        tree.heading('return_date', text='תאריך החזרה')
        tree.heading('days', text='ימי איחור')
        tree.heading('fine', text='קנס')

        tree.column('id', width=60, anchor='center')
        tree.column('book', width=150, anchor='e')
        tree.column('member', width=120, anchor='e')
        tree.column('return_date', width=100, anchor='center')
        tree.column('days', width=80, anchor='center')
        tree.column('fine', width=80, anchor='center')

        total_fine = 0
        for row in fines:
            loan_id, book_title, member_name, return_date, days_overdue = row
            fine = float(days_overdue) * Loan.FINE_PER_DAY
            total_fine += fine

            tree.insert('', tk.END, values=(
                loan_id,
                book_title,
                member_name,
                format_date_hebrew(return_date),
                int(days_overdue),
                f"{fine:.2f} ש\"ח"
            ))

        tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        tk.Label(
            frame,
            text=f"סה\"כ קנסות: {total_fine:.2f} ש\"ח",
            font=('Segoe UI', 14, 'bold'),
            fg='#e74c3c'
        ).pack(pady=10)

    def _export(self) -> None:
        """ייצוא ל-CSV"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="loans_export.csv"
        )
        if filepath:
            loans_data = self.app.loan_repo.get_details()
            success, message = FileExporter.export_loans_to_csv(loans_data, filepath)
            if success:
                messagebox.showinfo("הצלחה", message)
            else:
                messagebox.showerror("שגיאה", message)
