# gui/pages/main_menu.py - תפריט ראשי
"""עמוד התפריט הראשי"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from gui.widgets import ModernButton, StatCard
from utils import DatabaseBackup


class MainMenuPage(ttk.Frame):
    """עמוד התפריט הראשי"""

    def __init__(self, parent, app):
        """
        אתחול התפריט הראשי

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
        header_frame = tk.Frame(self, bg=colors['header_bg'], height=120)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        # תוכן הכותרת
        header_content = tk.Frame(header_frame, bg=colors['header_bg'])
        header_content.pack(fill=tk.BOTH, expand=True, padx=20)

        # שם המשתמש וכפתור התנתקות (צד שמאל)
        user_frame = tk.Frame(header_content, bg=colors['header_bg'])
        user_frame.pack(side=tk.LEFT, pady=20)

        if self.app.current_user:
            tk.Label(
                user_frame,
                text=f"שלום, {self.app.current_user.full_name}",
                font=('Segoe UI', 11),
                fg=colors['header_fg'],
                bg=colors['header_bg']
            ).pack(side=tk.TOP, anchor='w')

            logout_btn = tk.Button(
                user_frame,
                text="התנתק",
                command=self.app.logout,
                font=('Segoe UI', 9),
                bg='#e74c3c',
                fg='white',
                relief='flat',
                cursor='hand2'
            )
            logout_btn.pack(side=tk.TOP, anchor='w', pady=(5, 0))

        # כותרת באמצע
        tk.Label(
            header_content,
            text="מערכת ניהול ספרייה אישית",
            font=('Segoe UI', 28, 'bold'),
            fg=colors['header_fg'],
            bg=colors['header_bg']
        ).pack(expand=True)

        # תוכן מרכזי
        content_frame = ttk.Frame(self)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)

        # סטטיסטיקות
        self._create_stats_section(content_frame)

        # כפתורי ניווט
        self._create_nav_buttons(content_frame)

        # תחתית
        self._create_footer(content_frame)

    def _create_stats_section(self, parent) -> None:
        """יצירת אזור הסטטיסטיקות"""
        stats = self.app.stats_repo.get_all()

        stats_frame = ttk.Frame(parent)
        stats_frame.pack(pady=(0, 30))

        # מיכל פנימי למרכוז הכרטיסים
        stats_inner = ttk.Frame(stats_frame)
        stats_inner.pack(anchor='center')

        # כרטיסי סטטיסטיקות
        stats_data = [
            ("ספרים", stats['total_books'], '#3498db'),
            ("זמינים", stats['available_books'], '#27ae60'),
            ("חברים", stats['total_members'], '#9b59b6'),
            ("השאלות פעילות", stats['active_loans'], '#f39c12'),
            ("באיחור", stats['overdue_loans'], '#e74c3c'),
        ]

        for title, value, color in stats_data:
            card = StatCard(stats_inner, title, value, color)
            card.pack(side=tk.RIGHT, padx=10)

    def _create_nav_buttons(self, parent) -> None:
        """יצירת כפתורי ניווט"""
        nav_frame = ttk.Frame(parent)
        nav_frame.pack(expand=True)

        buttons_data = [
            ("ניהול ספרים", self.app.show_books, '#27ae60'),
            ("ניהול חברים", self.app.show_members, '#3498db'),
            ("ניהול השאלות", self.app.show_loans, '#f39c12'),
            ("דוחות וסטטיסטיקות", self.app.show_reports, '#9b59b6'),
        ]

        for i, (text, command, color) in enumerate(buttons_data):
            btn = tk.Button(
                nav_frame,
                text=text,
                command=command,
                font=('Segoe UI', 14),
                width=18,
                height=2,
                bg=color,
                fg='white',
                activebackground=color,
                activeforeground='white',
                relief='flat',
                cursor='hand2'
            )
            btn.grid(row=i // 2, column=i % 2, padx=15, pady=15)

    def _create_footer(self, parent) -> None:
        """יצירת תחתית"""
        footer_frame = ttk.Frame(parent)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(20, 0))

        # כפתור מצב כהה/בהיר
        ModernButton(
            footer_frame,
            text=self.theme.get_toggle_text(),
            command=self._toggle_theme,
            style='secondary'
        ).pack(side=tk.LEFT, padx=5)

        # כפתור גיבוי
        ModernButton(
            footer_frame,
            text="גיבוי מסד נתונים",
            command=self._backup,
            style='secondary'
        ).pack(side=tk.LEFT, padx=5)

        # כפתור שחזור
        ModernButton(
            footer_frame,
            text="שחזור מסד נתונים",
            command=self._restore,
            style='secondary'
        ).pack(side=tk.LEFT, padx=5)

        # כפתור לוג מערכת
        ModernButton(
            footer_frame,
            text="לוג מערכת",
            command=self._show_log,
            style='secondary'
        ).pack(side=tk.LEFT, padx=5)

        # כפתור ניהול משתמשים (רק למנהלים)
        if self.app.current_user and self.app.current_user.is_admin:
            ModernButton(
                footer_frame,
                text="ניהול משתמשים",
                command=self._show_user_management,
                style='secondary'
            ).pack(side=tk.LEFT, padx=5)

        # כפתור יציאה
        ModernButton(
            footer_frame,
            text="יציאה",
            command=self.app.root.quit,
            style='danger'
        ).pack(side=tk.RIGHT, padx=5)

    def _toggle_theme(self) -> None:
        """החלפת ערכת נושא"""
        self.app.toggle_theme()

    def _backup(self) -> None:
        """גיבוי מסד הנתונים"""
        success, message = DatabaseBackup.backup("library.db")
        if success:
            messagebox.showinfo("גיבוי", f"הגיבוי נשמר בהצלחה:\n{message}")
        else:
            messagebox.showerror("שגיאה", message)

    def _restore(self) -> None:
        """שחזור מסד הנתונים"""
        # קבלת רשימת גיבויים קיימים
        backups = DatabaseBackup.list_backups()

        if not backups:
            # אם אין גיבויים, לאפשר בחירת קובץ ידנית
            backup_path = filedialog.askopenfilename(
                title="בחר קובץ גיבוי לשחזור",
                filetypes=[("Database files", "*.db"), ("All files", "*.*")],
                initialdir="backups"
            )
            if not backup_path:
                return
        else:
            # הצגת דיאלוג בחירת גיבוי
            backup_path = self._show_backup_selection(backups)
            if not backup_path:
                return

        # אישור השחזור
        if not messagebox.askyesno(
            "אישור שחזור",
            "האם אתה בטוח שברצונך לשחזר את מסד הנתונים?\n\n"
            "פעולה זו תחליף את כל הנתונים הנוכחיים!"
        ):
            return

        # סגירת חיבור למסד הנתונים לפני השחזור
        self.app.db.close()

        # ביצוע השחזור
        success, message = DatabaseBackup.restore(backup_path, "library.db")

        if success:
            messagebox.showinfo("שחזור", "מסד הנתונים שוחזר בהצלחה!\n\nהמערכת תופעל מחדש.")
            # פתיחת חיבור חדש ורענון
            from db import Database, BookRepository, MemberRepository, LoanRepository, StatisticsRepository
            self.app.db = Database("library.db")
            self.app.book_repo = BookRepository(self.app.db)
            self.app.member_repo = MemberRepository(self.app.db)
            self.app.loan_repo = LoanRepository(self.app.db)
            self.app.stats_repo = StatisticsRepository(self.app.db)
            self.app.show_main_menu()
        else:
            # פתיחת חיבור מחדש במקרה של כישלון
            from db import Database, BookRepository, MemberRepository, LoanRepository, StatisticsRepository
            self.app.db = Database("library.db")
            self.app.book_repo = BookRepository(self.app.db)
            self.app.member_repo = MemberRepository(self.app.db)
            self.app.loan_repo = LoanRepository(self.app.db)
            self.app.stats_repo = StatisticsRepository(self.app.db)
            messagebox.showerror("שגיאה", message)

    def _show_backup_selection(self, backups: list) -> str:
        """הצגת דיאלוג בחירת גיבוי"""
        import os

        # יצירת חלון בחירה
        dialog = tk.Toplevel(self.app.root)
        dialog.title("בחירת גיבוי לשחזור")
        dialog.geometry("500x300")
        dialog.resizable(False, False)
        dialog.transient(self.app.root)
        dialog.grab_set()

        selected_backup = [None]

        # כותרת
        tk.Label(
            dialog,
            text="בחר גיבוי לשחזור:",
            font=('Segoe UI', 12, 'bold')
        ).pack(pady=10)

        # רשימת גיבויים
        listbox_frame = ttk.Frame(dialog)
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        listbox = tk.Listbox(
            listbox_frame,
            font=('Segoe UI', 10),
            yscrollcommand=scrollbar.set
        )
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)

        # הוספת גיבויים לרשימה
        for backup in backups:
            filename = os.path.basename(backup)
            listbox.insert(tk.END, filename)

        def on_select():
            selection = listbox.curselection()
            if selection:
                selected_backup[0] = backups[selection[0]]
            dialog.destroy()

        def on_cancel():
            dialog.destroy()

        # כפתורים
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame,
            text="שחזר",
            command=on_select,
            font=('Segoe UI', 10),
            bg='#27ae60',
            fg='white',
            width=10
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame,
            text="ביטול",
            command=on_cancel,
            font=('Segoe UI', 10),
            bg='#95a5a6',
            fg='white',
            width=10
        ).pack(side=tk.LEFT, padx=5)

        dialog.wait_window()
        return selected_backup[0]

    def _show_log(self) -> None:
        """הצגת לוג המערכת"""
        from utils import format_date_hebrew

        # יצירת חלון
        dialog = tk.Toplevel(self.app.root)
        dialog.title("לוג מערכת")
        dialog.geometry("900x700")
        dialog.transient(self.app.root)

        frame = ttk.Frame(dialog, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)

        # כותרת
        ttk.Label(
            frame,
            text="לוג פעולות המערכת",
            font=('Segoe UI', 14, 'bold')
        ).pack(pady=(0, 15))

        # טבלת לוגים
        columns = ('timestamp', 'username', 'action', 'details')
        tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        tree.heading('timestamp', text='תאריך ושעה')
        tree.heading('username', text='משתמש')
        tree.heading('action', text='פעולה')
        tree.heading('details', text='פרטים')

        tree.column('timestamp', width=140, anchor='center')
        tree.column('username', width=100, anchor='center')
        tree.column('action', width=120, anchor='center')
        tree.column('details', width=380, anchor='e')

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        # טעינת לוגים
        logs = self.app.log_repo.get_all(100)
        for log in logs:
            tree.insert('', tk.END, values=(
                log.timestamp,
                log.username,
                log.action,
                log.details or ''
            ))

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # כפתור סגירה
        tk.Button(
            dialog,
            text="סגור",
            command=dialog.destroy,
            font=('Segoe UI', 10),
            bg='#95a5a6',
            fg='white',
            width=10
        ).pack(pady=10)

    def _show_user_management(self) -> None:
        """הצגת חלון ניהול משתמשים"""
        from gui.dialogs import UserManagementDialog
        from services import UserService
        user_service = UserService(self.app.user_repo, self.app.log_repo)
        UserManagementDialog(self.app.root, user_service, self.app.current_user)
