# utils/helpers.py - פונקציות עזר כלליות
"""פונקציות עזר כלליות"""

from datetime import datetime


def format_date_hebrew(date_str: str) -> str:
    """
    המרת תאריך לפורמט עברי

    :param date_str: תאריך בפורמט YYYY-MM-DD
    :return: תאריך בפורמט DD/MM/YYYY
    """
    if not date_str:
        return ""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d/%m/%Y")
    except ValueError:
        return date_str


def clean_isbn(isbn: str) -> str:
    """
    ניקוי מספר ISBN

    :param isbn: מספר ISBN
    :return: ISBN נקי (ללא מקפים ורווחים)
    """
    return isbn.replace("-", "").replace(" ", "")


def get_status_color(status: str) -> str:
    """
    קבלת צבע לפי סטטוס

    :param status: סטטוס
    :return: קוד צבע
    """
    colors = {
        'available': '#28a745',  # ירוק
        'borrowed': '#ffc107',   # צהוב
        'active': '#17a2b8',     # כחול
        'returned': '#6c757d',   # אפור
        'overdue': '#dc3545'     # אדום
    }
    return colors.get(status, '#000000')
