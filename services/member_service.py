# services/member_service.py - שירות חברים
"""
שירות לניהול חברים - מפריד לוגיקה עסקית מהממשק
"""

from typing import Optional, Tuple, List
from models import Member, User
from db.member_repository import MemberRepository
from db.log_repository import LogRepository


class MemberService:
    """שירות לניהול חברים"""

    # קודי תוצאה
    SUCCESS = "success"
    ERROR_EMAIL_EXISTS = "email_exists"
    ERROR_DATABASE = "database_error"
    ERROR_HAS_ACTIVE_LOANS = "has_active_loans"
    ERROR_NOT_FOUND = "not_found"

    def __init__(self, member_repo: MemberRepository, log_repo: LogRepository,
                 loan_repo=None):
        """
        אתחול השירות

        :param member_repo: מאגר חברים
        :param log_repo: מאגר לוגים
        :param loan_repo: מאגר השאלות (לבדיקת השאלות פעילות)
        """
        self.member_repo = member_repo
        self.log_repo = log_repo
        self.loan_repo = loan_repo

    def add_member(self, member: Member, added_by_user: User) -> Tuple[bool, str]:
        """
        הוספת חבר חדש

        :param member: אובייקט החבר
        :param added_by_user: המשתמש שמוסיף
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        member_id = self.member_repo.add(member)
        if member_id:
            self.log_repo.log(
                "הוספת חבר",
                f"נוסף חבר: {member.name} ({member.email})",
                added_by_user.user_id if added_by_user else None,
                added_by_user.username if added_by_user else None
            )
            return True, self.SUCCESS
        return False, self.ERROR_EMAIL_EXISTS

    def update_member(self, member: Member, updated_by_user: User) -> Tuple[bool, str]:
        """
        עדכון חבר קיים

        :param member: אובייקט החבר המעודכן
        :param updated_by_user: המשתמש שמעדכן
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        if self.member_repo.update(member):
            self.log_repo.log(
                "עריכת חבר",
                f"עודכן חבר: {member.name} ({member.email})",
                updated_by_user.user_id if updated_by_user else None,
                updated_by_user.username if updated_by_user else None
            )
            return True, self.SUCCESS
        return False, self.ERROR_DATABASE

    def deactivate_member(self, member_id: int, member_name: str,
                          deactivated_by_user: User) -> Tuple[bool, str]:
        """
        השבתת חבר (מחיקה רכה)

        :param member_id: מזהה החבר
        :param member_name: שם החבר
        :param deactivated_by_user: המשתמש שמשבית
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        # בדיקה אם לחבר יש השאלות פעילות
        if self.loan_repo:
            active_loans = self.loan_repo.get_active_by_member(member_id)
            if active_loans:
                return False, self.ERROR_HAS_ACTIVE_LOANS

        if self.member_repo.delete(member_id):
            self.log_repo.log(
                "השבתת חבר",
                f"הושבת חבר: {member_name}",
                deactivated_by_user.user_id if deactivated_by_user else None,
                deactivated_by_user.username if deactivated_by_user else None
            )
            return True, self.SUCCESS
        return False, self.ERROR_DATABASE

    def activate_member(self, member_id: int, member_name: str,
                        activated_by_user: User) -> Tuple[bool, str]:
        """
        הפעלת חבר מחדש

        :param member_id: מזהה החבר
        :param member_name: שם החבר
        :param activated_by_user: המשתמש שמפעיל
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        if self.member_repo.activate(member_id):
            self.log_repo.log(
                "הפעלת חבר",
                f"הופעל מחדש חבר: {member_name}",
                activated_by_user.user_id if activated_by_user else None,
                activated_by_user.username if activated_by_user else None
            )
            return True, self.SUCCESS
        return False, self.ERROR_DATABASE

    def get_member(self, member_id: int) -> Optional[Member]:
        """שליפת חבר לפי מזהה"""
        return self.member_repo.get(member_id)

    def get_all_members(self, include_inactive: bool = False) -> List[Member]:
        """שליפת כל החברים"""
        return self.member_repo.get_all(include_inactive=include_inactive)

    def get_inactive_members(self) -> List[Member]:
        """שליפת חברים לא פעילים"""
        return self.member_repo.get_inactive()

    def search_members(self, query: str, include_inactive: bool = False) -> List[Member]:
        """חיפוש חברים"""
        return self.member_repo.search(query, include_inactive=include_inactive)
