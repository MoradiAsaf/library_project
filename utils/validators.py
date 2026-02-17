# utils/validators.py - פונקציות ולידציה
"""מחלקה לבדיקת תקינות קלט"""

import re
from datetime import datetime
from typing import Tuple


class Validator:
    """מחלקה לבדיקת תקינות קלט"""

    @staticmethod
    def validate_isbn(isbn: str) -> Tuple[bool, str]:
        """
        בדיקת תקינות מספר ISBN (13 ספרות)

        :param isbn: מספר ISBN לבדיקה
        :return: tuple של (האם תקין, הודעת שגיאה)
        """
        # הסרת מקפים ורווחים
        isbn = isbn.replace("-", "").replace(" ", "")

        if len(isbn) != 13:
            return False, "מספר ISBN חייב להכיל 13 ספרות"

        if not isbn.isdigit():
            return False, "מספר ISBN חייב להכיל ספרות בלבד"

        # בדיקת ספרת ביקורת (ISBN-13)
        total = 0
        for i, digit in enumerate(isbn[:-1]):
            if i % 2 == 0:
                total += int(digit)
            else:
                total += int(digit) * 3

        check_digit = (10 - (total % 10)) % 10
        if check_digit != int(isbn[-1]):
            return False, "מספר ISBN לא תקין (ספרת ביקורת שגויה)"

        return True, ""

    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """
        בדיקת תקינות כתובת אימייל

        :param email: כתובת אימייל לבדיקה
        :return: tuple של (האם תקין, הודעת שגיאה)
        """
        if not email:
            return False, "כתובת אימייל היא שדה חובה"

        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "כתובת אימייל לא תקינה"

        return True, ""

    @staticmethod
    def validate_phone(phone: str) -> Tuple[bool, str]:
        """
        בדיקת תקינות מספר טלפון

        :param phone: מספר טלפון לבדיקה
        :return: tuple של (האם תקין, הודעת שגיאה)
        """
        if not phone:
            return True, ""  # טלפון הוא שדה אופציונלי

        cleaned = re.sub(r'[^\d+]', '', phone)

        if len(cleaned) < 9 or len(cleaned) > 15:
            return False, "מספר טלפון חייב להכיל בין 9 ל-15 ספרות"

        return True, ""

    @staticmethod
    def validate_year(year: str) -> Tuple[bool, str]:
        """
        בדיקת תקינות שנת הוצאה

        :param year: שנה לבדיקה
        :return: tuple של (האם תקין, הודעת שגיאה)
        """
        if not year:
            return True, ""  # שנה היא שדה אופציונלי

        try:
            year_int = int(year)
        except ValueError:
            return False, "שנה חייבת להיות מספר"

        current_year = datetime.now().year

        if year_int < 1450:
            return False, "שנת הוצאה לא יכולה להיות לפני 1450"
        if year_int > current_year:
            return False, f"שנת הוצאה לא יכולה להיות אחרי {current_year}"

        return True, ""

    @staticmethod
    def validate_required(value: str, field_name: str) -> Tuple[bool, str]:
        """
        בדיקת שדה חובה

        :param value: ערך לבדיקה
        :param field_name: שם השדה להודעת שגיאה
        :return: tuple של (האם תקין, הודעת שגיאה)
        """
        if not value or not value.strip():
            return False, f"{field_name} הוא שדה חובה"
        return True, ""

    @staticmethod
    def validate_date(date_str: str) -> Tuple[bool, str]:
        """
        בדיקת תקינות תאריך בפורמט YYYY-MM-DD

        :param date_str: תאריך לבדיקה
        :return: tuple של (האם תקין, הודעת שגיאה)
        """
        if not date_str:
            return False, "תאריך הוא שדה חובה"

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True, ""
        except ValueError:
            return False, "פורמט תאריך לא תקין (צריך להיות YYYY-MM-DD)"
