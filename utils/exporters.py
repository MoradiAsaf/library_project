# utils/exporters.py - ייצוא נתונים
"""מחלקה לייצוא נתונים לקבצים"""

import csv
from datetime import datetime
from typing import List, Tuple


class FileExporter:
    """מחלקה לייצוא נתונים לקבצים"""

    @staticmethod
    def export_books_to_csv(books: List, filepath: str) -> Tuple[bool, str]:
        """
        ייצוא רשימת ספרים לקובץ CSV

        :param books: רשימת ספרים לייצוא
        :param filepath: נתיב הקובץ
        :return: tuple של (האם הצליח, הודעה)
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(['ISBN', 'שם הספר', 'מחבר', 'ז\'אנר', 'שנת הוצאה', 'סטטוס', 'תאריך הוספה'])

                for book in books:
                    status_heb = 'זמין' if book.status == 'available' else 'מושאל'
                    writer.writerow([
                        book.isbn,
                        book.title,
                        book.author,
                        book.genre,
                        book.publication_year,
                        status_heb,
                        book.added_date
                    ])
            return True, f"הקובץ נשמר בהצלחה: {filepath}"
        except Exception as e:
            return False, f"שגיאה בשמירת הקובץ: {str(e)}"

    @staticmethod
    def export_members_to_csv(members: List, filepath: str) -> Tuple[bool, str]:
        """
        ייצוא רשימת חברים לקובץ CSV

        :param members: רשימת חברים לייצוא
        :param filepath: נתיב הקובץ
        :return: tuple של (האם הצליח, הודעה)
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(['מזהה', 'שם', 'אימייל', 'טלפון', 'תאריך הצטרפות', 'חוב', 'סטטוס'])

                for member in members:
                    status = "פעיל" if member.is_active else "לא פעיל"
                    debt_str = f"₪{member.debt:.2f}" if member.debt > 0 else ""
                    writer.writerow([
                        member.member_id,
                        member.name,
                        member.email,
                        member.phone,
                        member.join_date,
                        debt_str,
                        status
                    ])
            return True, f"הקובץ נשמר בהצלחה: {filepath}"
        except Exception as e:
            return False, f"שגיאה בשמירת הקובץ: {str(e)}"

    @staticmethod
    def export_loans_to_csv(loans_data: List[Tuple], filepath: str) -> Tuple[bool, str]:
        """
        ייצוא רשימת השאלות לקובץ CSV

        :param loans_data: נתוני השאלות (מה-JOIN)
        :param filepath: נתיב הקובץ
        :return: tuple של (האם הצליח, הודעה)
        """
        try:
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                writer.writerow(['מזהה', 'שם הספר', 'ISBN', 'שם החבר', 'תאריך השאלה', 'תאריך החזרה', 'סטטוס'])

                status_map = {'active': 'פעיל', 'returned': 'הוחזר', 'overdue': 'באיחור'}

                for row in loans_data:
                    writer.writerow([
                        row[0],  # loan_id
                        row[1],  # title
                        row[2],  # isbn
                        row[3],  # member name
                        row[5],  # loan_date
                        row[6],  # return_date
                        status_map.get(row[8], row[8])  # status
                    ])
            return True, f"הקובץ נשמר בהצלחה: {filepath}"
        except Exception as e:
            return False, f"שגיאה בשמירת הקובץ: {str(e)}"

    @staticmethod
    def export_report_to_txt(report_data: dict, filepath: str) -> Tuple[bool, str]:
        """
        ייצוא דוח סטטיסטיקות לקובץ טקסט

        :param report_data: נתוני הדוח
        :param filepath: נתיב הקובץ
        :return: tuple של (האם הצליח, הודעה)
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as file:
                file.write("=" * 50 + "\n")
                file.write("       דוח סטטיסטיקות ספרייה\n")
                file.write(f"       {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
                file.write("=" * 50 + "\n\n")

                file.write("סיכום כללי:\n")
                file.write("-" * 30 + "\n")
                file.write(f"מספר ספרים כולל: {report_data.get('total_books', 0)}\n")
                file.write(f"ספרים זמינים: {report_data.get('available_books', 0)}\n")
                file.write(f"ספרים מושאלים: {report_data.get('borrowed_books', 0)}\n")
                file.write(f"מספר חברים: {report_data.get('total_members', 0)}\n")
                file.write(f"השאלות פעילות: {report_data.get('active_loans', 0)}\n")
                file.write(f"השאלות באיחור: {report_data.get('overdue_loans', 0)}\n\n")

                if 'popular_books' in report_data and report_data['popular_books']:
                    file.write("ספרים פופולריים:\n")
                    file.write("-" * 30 + "\n")
                    for i, book in enumerate(report_data['popular_books'], 1):
                        file.write(f"{i}. {book[0]} - {book[1]} ({book[2]} השאלות)\n")
                    file.write("\n")

                if 'active_members' in report_data and report_data['active_members']:
                    file.write("חברים פעילים:\n")
                    file.write("-" * 30 + "\n")
                    for i, member in enumerate(report_data['active_members'], 1):
                        file.write(f"{i}. {member[0]} ({member[2]} השאלות)\n")

            return True, f"הדוח נשמר בהצלחה: {filepath}"
        except Exception as e:
            return False, f"שגיאה בשמירת הדוח: {str(e)}"
