# gui/pages/members.py - עמוד ניהול חברים
"""עמוד ניהול חברים"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from gui.pages.base import BasePage
from gui.widgets import ModernButton, SearchBar
from gui.dialogs import MemberDialog
from utils import FileExporter, format_date_hebrew
from models import Loan


class MembersPage(BasePage):
    """עמוד ניהול חברים"""

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.show_inactive = False  # האם להציג חברים לא פעילים
        self._create_widgets()
        self.refresh()

    def _create_widgets(self) -> None:
        """יצירת הווידג'טים"""
        # כותרת
        self.create_header("ניהול חברים")

        # סרגל כלים
        toolbar = self.create_toolbar()
        self.search_bar = SearchBar(toolbar, on_search=self._filter)
        self.search_bar.pack(side=tk.RIGHT)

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

        columns = ('id', 'name', 'email', 'phone', 'join_date', 'debt', 'status')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings')

        headers = {
            'id': ('מזהה', 60),
            'name': ('שם', 150),
            'email': ('אימייל', 180),
            'phone': ('טלפון', 110),
            'join_date': ('תאריך הצטרפות', 110),
            'debt': ('חוב', 80),
            'status': ('סטטוס', 80)
        }

        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            anchor = 'w' if col == 'email' else ('e' if col == 'name' else 'center')
            self.tree.column(col, width=width, anchor=anchor)

        # צבעים לשורות
        self.tree.tag_configure('has_debt', foreground='#e74c3c')
        self.tree.tag_configure('inactive', foreground='#95a5a6')

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_action_buttons(self, parent) -> None:
        """יצירת כפתורי פעולה"""
        ModernButton(parent, text="הוספת חבר", command=self._add_member,
                     style='success').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="עריכת חבר", command=self._edit_member,
                     style='primary').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="מחיקת חבר", command=self._delete_member,
                     style='danger').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="הפעלת חבר", command=self._activate_member,
                     style='success').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="הצגת השאלות", command=self._show_loans,
                     style='secondary').pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="תשלום חוב", command=self._pay_debt,
                     style='warning').pack(side=tk.RIGHT, padx=5)

        # כפתור הצגת לא פעילים
        self.toggle_inactive_btn = ModernButton(
            parent,
            text="הצג לא פעילים",
            command=self._toggle_inactive,
            style='secondary'
        )
        self.toggle_inactive_btn.pack(side=tk.RIGHT, padx=5)

        ModernButton(parent, text="ייצוא ל-CSV", command=self._export,
                     style='secondary').pack(side=tk.LEFT, padx=5)

    def refresh(self) -> None:
        """רענון הטבלה"""
        self._load_members()

    def _load_members(self) -> None:
        """טעינת חברים"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        members = self.app.member_repo.get_all(include_inactive=self.show_inactive)
        for member in members:
            # הצגת חוב
            debt_str = f"₪{member.debt:.2f}" if member.debt > 0 else ""
            status_str = "פעיל" if member.is_active else "לא פעיל"

            # קביעת צבע השורה
            if not member.is_active:
                tags = ('inactive',)
            elif member.debt > 0:
                tags = ('has_debt',)
            else:
                tags = ()

            self.tree.insert('', tk.END, values=(
                member.member_id,
                member.name,
                member.email,
                member.phone or '',
                format_date_hebrew(member.join_date),
                debt_str,
                status_str
            ), tags=tags)

    def _filter(self, query: str) -> None:
        """סינון חברים"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        query = query.lower()
        members = self.app.member_repo.get_all(include_inactive=self.show_inactive)

        for member in members:
            if query and not (query in member.name.lower() or query in member.email.lower()):
                continue

            debt_str = f"₪{member.debt:.2f}" if member.debt > 0 else ""
            status_str = "פעיל" if member.is_active else "לא פעיל"

            # קביעת צבע השורה
            if not member.is_active:
                tags = ('inactive',)
            elif member.debt > 0:
                tags = ('has_debt',)
            else:
                tags = ()

            self.tree.insert('', tk.END, values=(
                member.member_id,
                member.name,
                member.email,
                member.phone or '',
                format_date_hebrew(member.join_date),
                debt_str,
                status_str
            ), tags=tags)

    def _add_member(self) -> None:
        """הוספת חבר"""
        MemberDialog(self, on_save=self._save_member)

    def _edit_member(self) -> None:
        """עריכת חבר"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("שגיאה", "יש לבחור חבר לעריכה")
            return

        member_id = self.tree.item(selected[0])['values'][0]
        member = self.app.member_repo.get(member_id)

        if member:
            MemberDialog(self, on_save=self._save_member, member=member)

    def _save_member(self, member, is_edit: bool) -> bool:
        """שמירת חבר"""
        if is_edit:
            if self.app.member_repo.update(member):
                self.app.log_action("עריכת חבר", f"נערך חבר: {member.name} (מזהה: {member.member_id})")
                messagebox.showinfo("הצלחה", "החבר עודכן בהצלחה!")
                self.refresh()
                return True
            else:
                messagebox.showerror("שגיאה", "שגיאה בעדכון או שהאימייל כבר קיים")
                return False
        else:
            member_id = self.app.member_repo.add(member)
            if member_id:
                self.app.log_action("הוספת חבר", f"נוסף חבר: {member.name} (מזהה: {member_id})")
                messagebox.showinfo("הצלחה", f"החבר נוסף בהצלחה! מזהה: {member_id}")
                self.refresh()
                return True
            else:
                messagebox.showerror("שגיאה", "כתובת האימייל כבר קיימת במערכת")
                return False

    def _delete_member(self) -> None:
        """השבתת חבר (מחיקה רכה)"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("שגיאה", "יש לבחור חבר להשבתה")
            return

        item = self.tree.item(selected[0])['values']
        member_id, name = item[0], item[1]

        # בדיקה אם החבר כבר לא פעיל
        member = self.app.member_repo.get(member_id)
        if member and not member.is_active:
            messagebox.showwarning("שגיאה", "החבר כבר לא פעיל")
            return

        # בדיקת חוב
        if member and member.debt > 0:
            messagebox.showerror("שגיאה", f"לא ניתן להשבית חבר עם חוב של ₪{member.debt:.2f}")
            return

        # בדיקת השאלות פעילות
        active_loans = self.app.loan_repo.get_active_by_member(member_id)
        if active_loans:
            messagebox.showerror("שגיאה", "לא ניתן להשבית חבר עם השאלות פעילות")
            return

        if messagebox.askyesno("אישור השבתה",
                               f"האם להשבית את החבר '{name}'?\n\n"
                               "החבר יסומן כלא פעיל ולא יופיע ברשימות הרגילות.\n"
                               "ניתן להפעיל אותו מחדש בכל עת."):
            if self.app.member_repo.delete(member_id):
                self.app.log_action("השבתת חבר", f"הושבת חבר: {name} (מזהה: {member_id})")
                messagebox.showinfo("הצלחה", "החבר הושבת בהצלחה!")
                self.refresh()
            else:
                messagebox.showerror("שגיאה", "שגיאה בהשבתת החבר")

    def _activate_member(self) -> None:
        """הפעלת חבר מחדש"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("שגיאה", "יש לבחור חבר להפעלה")
            return

        item = self.tree.item(selected[0])['values']
        member_id, name = item[0], item[1]

        # בדיקה אם החבר כבר פעיל
        member = self.app.member_repo.get(member_id)
        if member and member.is_active:
            messagebox.showwarning("מידע", "החבר כבר פעיל")
            return

        if messagebox.askyesno("אישור הפעלה", f"האם להפעיל מחדש את החבר '{name}'?"):
            if self.app.member_repo.activate(member_id):
                self.app.log_action("הפעלת חבר", f"הופעל מחדש חבר: {name} (מזהה: {member_id})")
                messagebox.showinfo("הצלחה", "החבר הופעל מחדש בהצלחה!")
                self.refresh()
            else:
                messagebox.showerror("שגיאה", "שגיאה בהפעלת החבר")

    def _toggle_inactive(self) -> None:
        """מעבר בין הצגת כל החברים לחברים פעילים בלבד"""
        self.show_inactive = not self.show_inactive
        if self.show_inactive:
            self.toggle_inactive_btn.config(text="הסתר לא פעילים")
        else:
            self.toggle_inactive_btn.config(text="הצג לא פעילים")
        self.refresh()

    def _show_loans(self) -> None:
        """הצגת השאלות של חבר"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("שגיאה", "יש לבחור חבר")
            return

        item = self.tree.item(selected[0])['values']
        member_id, name = item[0], item[1]

        # יצירת חלון
        dialog = tk.Toplevel(self)
        dialog.title(f"השאלות של {name}")
        dialog.geometry("700x450")
        dialog.transient(self)

        frame = ttk.Frame(dialog, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)

        # קנסות
        fine = self.app.loan_repo.get_member_fines(member_id)
        if fine > 0:
            fine_label = tk.Label(
                frame,
                text=f"קנס לתשלום: {fine:.2f} ש\"ח",
                font=('Segoe UI', 12, 'bold'),
                fg='#e74c3c'
            )
            fine_label.pack(pady=10)

        # טבלת השאלות
        columns = ('id', 'book', 'loan_date', 'return_date', 'status')
        tree = ttk.Treeview(frame, columns=columns, show='headings', height=12)

        tree.heading('id', text='מזהה')
        tree.heading('book', text='ספר')
        tree.heading('loan_date', text='תאריך השאלה')
        tree.heading('return_date', text='תאריך החזרה')
        tree.heading('status', text='סטטוס')

        tree.column('id', width=60, anchor='center')
        tree.column('book', width=200, anchor='e')
        tree.column('loan_date', width=100, anchor='center')
        tree.column('return_date', width=100, anchor='center')
        tree.column('status', width=80, anchor='center')

        tree.tag_configure('overdue', foreground='#e74c3c')

        loans = self.app.loan_repo.get_by_member(member_id)
        for loan in loans:
            book = self.app.book_repo.get(loan.book_isbn)
            book_title = book.title if book else loan.book_isbn
            status_text = loan.get_status_hebrew()
            tags = ('overdue',) if status_text == 'באיחור' else ()

            tree.insert('', tk.END, values=(
                loan.loan_id,
                book_title,
                format_date_hebrew(loan.loan_date),
                format_date_hebrew(loan.return_date),
                status_text
            ), tags=tags)

        tree.pack(fill=tk.BOTH, expand=True)

    def _pay_debt(self) -> None:
        """תשלום חוב"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("שגיאה", "יש לבחור חבר")
            return

        item = self.tree.item(selected[0])['values']
        member_id, name = item[0], item[1]

        member = self.app.member_repo.get(member_id)
        if not member or member.debt <= 0:
            messagebox.showinfo("מידע", f"לחבר '{name}' אין חוב לתשלום")
            return

        # יצירת חלון תשלום
        dialog = tk.Toplevel(self)
        dialog.title(f"תשלום חוב - {name}")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # כותרת
        ttk.Label(
            frame,
            text=f"תשלום חוב עבור: {name}",
            font=('Segoe UI', 14, 'bold')
        ).pack(pady=(0, 20))

        # סכום חוב נוכחי
        tk.Label(
            frame,
            text=f"סכום חוב נוכחי: ₪{member.debt:.2f}",
            font=('Segoe UI', 16, 'bold'),
            fg='#e74c3c'
        ).pack(pady=10)

        # שדה סכום תשלום
        amount_frame = ttk.Frame(frame)
        amount_frame.pack(pady=15)

        ttk.Label(amount_frame, text="סכום לתשלום: ₪").pack(side=tk.LEFT)
        amount_var = tk.StringVar(value=str(member.debt))
        amount_entry = ttk.Entry(amount_frame, textvariable=amount_var, width=12)
        amount_entry.pack(side=tk.LEFT, padx=5)

        def do_payment():
            """ביצוע תשלום"""
            try:
                amount = float(amount_var.get())
                if amount <= 0:
                    messagebox.showerror("שגיאה", "סכום התשלום חייב להיות חיובי")
                    return
                if amount > member.debt:
                    messagebox.showerror("שגיאה", f"סכום התשלום לא יכול להיות גבוה מהחוב (₪{member.debt:.2f})")
                    return

                if self.app.member_repo.pay_debt(member_id, amount):
                    self.app.log_action("תשלום חוב", f"תשלום ₪{amount:.2f} עבור: {name} (מזהה: {member_id})")
                    remaining = member.debt - amount
                    if remaining > 0:
                        messagebox.showinfo("הצלחה", f"תשלום של ₪{amount:.2f} התקבל!\n\nיתרת חוב: ₪{remaining:.2f}")
                    else:
                        messagebox.showinfo("הצלחה", "החוב שולם במלואו!")
                    dialog.destroy()
                    self.refresh()
                else:
                    messagebox.showerror("שגיאה", "שגיאה בביצוע התשלום")
            except ValueError:
                messagebox.showerror("שגיאה", "יש להזין סכום תקין")

        def clear_debt():
            """איפוס חוב מלא"""
            if messagebox.askyesno("אישור", f"האם לסמן את החוב של ₪{member.debt:.2f} כשולם?"):
                if self.app.member_repo.clear_debt(member_id):
                    self.app.log_action("איפוס חוב", f"אופס חוב ₪{member.debt:.2f} עבור: {name} (מזהה: {member_id})")
                    messagebox.showinfo("הצלחה", "החוב סומן כשולם!")
                    dialog.destroy()
                    self.refresh()
                else:
                    messagebox.showerror("שגיאה", "שגיאה באיפוס החוב")

        # כפתורים
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=20)

        tk.Button(
            btn_frame,
            text="תשלום",
            command=do_payment,
            font=('Segoe UI', 11),
            bg='#27ae60',
            fg='white',
            width=12
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame,
            text="החוב שולם",
            command=clear_debt,
            font=('Segoe UI', 11),
            bg='#3498db',
            fg='white',
            width=12
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame,
            text="ביטול",
            command=dialog.destroy,
            font=('Segoe UI', 11),
            bg='#95a5a6',
            fg='white',
            width=12
        ).pack(side=tk.LEFT, padx=5)

    def _export(self) -> None:
        """ייצוא ל-CSV"""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="members_export.csv"
        )
        if filepath:
            # ייצוא לפי המצב הנוכחי (עם או בלי לא פעילים)
            members = self.app.member_repo.get_all(include_inactive=self.show_inactive)
            success, message = FileExporter.export_members_to_csv(members, filepath)
            if success:
                messagebox.showinfo("הצלחה", message)
            else:
                messagebox.showerror("שגיאה", message)
