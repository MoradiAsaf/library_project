# main.py - נקודת הכניסה לתוכנית
# מערכת ניהול ספרייה אישית

"""
מערכת ניהול ספרייה אישית
========================

מערכת מלאה לניהול ספרייה אישית הכוללת:
- ניהול ספרים (הוספה, עריכה, מחיקה, חיפוש)
- ניהול חברים (הוספה, עריכה, מחיקה, חיפוש)
- ניהול השאלות (השאלה, החזרה, מעקב)
- דוחות וסטטיסטיקות
- ייצוא ל-CSV
- גיבוי ושחזור מסד נתונים

תכונות בונוס:
- Dark Mode - מצב כהה
- גרפים עם matplotlib
- מערכת קנסות לאיחורים

הפעלה:
    python main.py


--AsafMoradi--
"""

import tkinter as tk
import sys
import os

# תיקון קידוד לעברית בקונסול Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass

# הוספת התיקייה הנוכחית לנתיב
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui import LibraryApp
from db import Database, BookRepository, MemberRepository, LoanRepository
from models import Book, Member, Loan
from datetime import datetime, timedelta


def create_sample_data() -> None:
    """
    יצירת נתונים לדוגמה במסד הנתונים
    נקרא רק אם מסד הנתונים ריק
    """
    db = Database("library.db")
    book_repo = BookRepository(db)
    member_repo = MemberRepository(db)
    loan_repo = LoanRepository(db)

    # בדיקה אם יש כבר נתונים
    if book_repo.get_all():
        db.close()
        return

    print("יוצר נתונים לדוגמה...")

    # הוספת ספרים לדוגמה
    sample_books = [
        Book("9780134685991", "Effective Java", "Joshua Bloch", "תכנות", 2018),
        Book("9780596517748", "JavaScript: The Good Parts", "Douglas Crockford", "תכנות", 2008),
        Book("9780132350884", "Clean Code", "Robert C. Martin", "תכנות", 2008),
        Book("9780201633610", "Design Patterns", "Gang of Four", "תכנות", 1994),
        Book("9780062316097", "Sapiens", "Yuval Noah Harari", "היסטוריה", 2015),
        Book("9780062464347", "Homo Deus", "Yuval Noah Harari", "היסטוריה", 2017),
        Book("9780316769488", "The Catcher in the Rye", "J.D. Salinger", "רומן", 1951),
        Book("9780061120084", "To Kill a Mockingbird", "Harper Lee", "רומן", 1960),
        Book("9780451524935", "1984", "George Orwell", "מדע בדיוני", 1949),
        Book("9780060935467", "Harry Potter", "J.K. Rowling", "פנטזיה", 1997),
    ]

    for book in sample_books:
        book_repo.add(book)

    # הוספת חברים לדוגמה
    sample_members = [
        Member("ישראל ישראלי", "israel@example.com", "050-1234567"),
        Member("שרה כהן", "sara@example.com", "052-9876543"),
        Member("דוד לוי", "david@example.com", "054-5555555"),
        Member("רחל אברהם", "rachel@example.com", "053-1111111"),
        Member("משה פרץ", "moshe@example.com", "058-2222222"),
    ]

    member_ids = []
    for member in sample_members:
        member_id = member_repo.add(member)
        if member_id:
            member_ids.append(member_id)

    # יצירת השאלות לדוגמה
    if member_ids:
        # השאלה פעילה
        loan1 = Loan(
            book_isbn="9780134685991",
            member_id=member_ids[0],
            loan_date=(datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d"),
            return_date=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        )
        loan_repo.add(loan1)

        # השאלה באיחור
        loan2 = Loan(
            book_isbn="9780596517748",
            member_id=member_ids[1],
            loan_date=(datetime.now() - timedelta(days=20)).strftime("%Y-%m-%d"),
            return_date=(datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d")
        )
        loan_repo.add(loan2)

        # השאלה שהוחזרה - הכנסה ישירה
        db.cursor.execute('''
            INSERT INTO loans (book_isbn, member_id, loan_date, return_date, actual_return_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            "9780062316097",
            member_ids[2],
            (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"),
            (datetime.now() - timedelta(days=16)).strftime("%Y-%m-%d"),
            (datetime.now() - timedelta(days=17)).strftime("%Y-%m-%d"),
            "returned"
        ))
        db.commit()

    db.close()

    print("נתוני דוגמה נוצרו בהצלחה!")
    print(f"  - {len(sample_books)} ספרים")
    print(f"  - {len(sample_members)} חברים")
    print(f"  - 3 השאלות")


def main():
    """פונקציה ראשית - נקודת הכניסה לתוכנית"""
    print("=" * 50)
    print("מערכת ניהול ספרייה אישית")
    print("=" * 50)

    # יצירת נתונים לדוגמה (רק אם ריק)
    create_sample_data()

    # יצירת חלון ראשי
    root = tk.Tk()

    # יצירת האפליקציה
    app = LibraryApp(root)

    print("\nהמערכת פועלת...")
    print("לסגירה - סגור את החלון או לחץ על 'יציאה'")

    # הפעלת לולאת האירועים
    root.mainloop()

    print("\nהמערכת נסגרה. להתראות!")


if __name__ == "__main__":
    main()
