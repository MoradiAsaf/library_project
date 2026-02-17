# services/user_service.py - שירות משתמשים
"""
שירות לניהול משתמשים - מפריד לוגיקה עסקית מהממשק
"""

from typing import Optional, Tuple
from models import User
from db.user_repository import UserRepository
from db.log_repository import LogRepository


class UserService:
    """שירות לניהול משתמשים"""

    # קודי תוצאה
    SUCCESS = "success"
    ERROR_USERNAME_EXISTS = "username_exists"
    ERROR_INVALID_CREDENTIALS = "invalid_credentials"
    ERROR_DATABASE = "database_error"
    ERROR_CANNOT_DELETE_SELF = "cannot_delete_self"

    def __init__(self, user_repo: UserRepository, log_repo: LogRepository):
        """
        אתחול השירות

        :param user_repo: מאגר משתמשים
        :param log_repo: מאגר לוגים
        """
        self.user_repo = user_repo
        self.log_repo = log_repo

    def authenticate(self, username: str, password: str) -> Optional[User]:
        """
        אימות משתמש

        :param username: שם משתמש
        :param password: סיסמה
        :return: אובייקט משתמש אם האימות הצליח
        """
        user = self.user_repo.authenticate(username, password)
        if user:
            self.log_repo.log(
                "התחברות",
                f"המשתמש {username} התחבר למערכת",
                user.user_id,
                username
            )
        return user

    def register(self, username: str, password: str,
                 email: str, full_name: str) -> Tuple[Optional[User], str]:
        """
        הרשמת משתמש חדש

        :param username: שם משתמש
        :param password: סיסמה
        :param email: אימייל
        :param full_name: שם מלא
        :return: tuple של (משתמש, קוד תוצאה)
        """
        if self.user_repo.username_exists(username):
            return None, self.ERROR_USERNAME_EXISTS

        password_hash, _ = User.hash_password(password)
        new_user = User(
            username=username,
            password_hash=password_hash,
            email=email,
            full_name=full_name,
            is_admin=False
        )

        user_id = self.user_repo.add(new_user)
        if user_id:
            new_user.user_id = user_id
            self.log_repo.log(
                "הרשמה",
                f"משתמש חדש נרשם: {username}",
                user_id,
                username
            )
            return new_user, self.SUCCESS

        return None, self.ERROR_DATABASE

    def create_user(self, username: str, password: str, email: str,
                    full_name: str, is_admin: bool,
                    created_by_user: User) -> Tuple[bool, str]:
        """
        יצירת משתמש חדש (על ידי מנהל)

        :param username: שם משתמש
        :param password: סיסמה
        :param email: אימייל
        :param full_name: שם מלא
        :param is_admin: האם מנהל
        :param created_by_user: המשתמש שיוצר
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        if self.user_repo.username_exists(username):
            return False, self.ERROR_USERNAME_EXISTS

        password_hash, _ = User.hash_password(password)
        new_user = User(
            username=username,
            password_hash=password_hash,
            email=email,
            full_name=full_name,
            is_admin=is_admin
        )

        user_id = self.user_repo.add(new_user)
        if user_id:
            self.log_repo.log(
                "הוספת משתמש",
                f"נוסף משתמש חדש: {username}",
                created_by_user.user_id,
                created_by_user.username
            )
            return True, self.SUCCESS

        return False, self.ERROR_DATABASE

    def delete_user(self, user_id: int, username: str,
                    deleted_by_user: User) -> Tuple[bool, str]:
        """
        מחיקת משתמש

        :param user_id: מזהה המשתמש למחיקה
        :param username: שם המשתמש
        :param deleted_by_user: המשתמש שמוחק
        :return: tuple של (הצלחה, קוד תוצאה)
        """
        if user_id == deleted_by_user.user_id:
            return False, self.ERROR_CANNOT_DELETE_SELF

        if self.user_repo.delete(user_id):
            self.log_repo.log(
                "מחיקת משתמש",
                f"נמחק משתמש: {username}",
                deleted_by_user.user_id,
                deleted_by_user.username
            )
            return True, self.SUCCESS

        return False, self.ERROR_DATABASE

    def reset_password(self, user_id: int, username: str,
                       new_password: str, reset_by_user: User) -> bool:
        """
        איפוס סיסמה למשתמש

        :param user_id: מזהה המשתמש
        :param username: שם המשתמש
        :param new_password: סיסמה חדשה
        :param reset_by_user: המשתמש שמאפס
        :return: האם הפעולה הצליחה
        """
        if self.user_repo.change_password(user_id, new_password):
            self.log_repo.log(
                "איפוס סיסמה",
                f"אופסה סיסמה למשתמש: {username}",
                reset_by_user.user_id,
                reset_by_user.username
            )
            return True
        return False

    def get_all_users(self) -> list:
        """שליפת כל המשתמשים"""
        return self.user_repo.get_all()
