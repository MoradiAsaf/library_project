# utils/backup.py - גיבוי ושחזור
"""מחלקה לגיבוי ושחזור מסד נתונים"""

import os
import shutil
from datetime import datetime
from typing import List, Tuple


class DatabaseBackup:
    """מחלקה לגיבוי ושחזור מסד נתונים"""

    BACKUP_DIR = "backups"
    BACKUP_PREFIX = "library_backup_"

    @classmethod
    def backup(cls, db_path: str, backup_dir: str = None) -> Tuple[bool, str]:
        """
        גיבוי מסד נתונים

        :param db_path: נתיב מסד הנתונים
        :param backup_dir: תיקיית גיבויים
        :return: tuple של (האם הצליח, הודעה/נתיב הגיבוי)
        """
        backup_dir = backup_dir or cls.BACKUP_DIR

        try:
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"{cls.BACKUP_PREFIX}{timestamp}.db"
            backup_path = os.path.join(backup_dir, backup_filename)

            shutil.copy2(db_path, backup_path)

            return True, backup_path
        except Exception as e:
            return False, f"שגיאה בגיבוי: {str(e)}"

    @classmethod
    def restore(cls, backup_path: str, db_path: str) -> Tuple[bool, str]:
        """
        שחזור מסד נתונים מגיבוי

        :param backup_path: נתיב קובץ הגיבוי
        :param db_path: נתיב מסד הנתונים לשחזור אליו
        :return: tuple של (האם הצליח, הודעה)
        """
        try:
            if not os.path.exists(backup_path):
                return False, "קובץ הגיבוי לא נמצא"

            shutil.copy2(backup_path, db_path)

            return True, "מסד הנתונים שוחזר בהצלחה"
        except Exception as e:
            return False, f"שגיאה בשחזור: {str(e)}"

    @classmethod
    def list_backups(cls, backup_dir: str = None) -> List[str]:
        """
        רשימת קבצי גיבוי קיימים

        :param backup_dir: תיקיית גיבויים
        :return: רשימת נתיבי קבצי גיבוי
        """
        backup_dir = backup_dir or cls.BACKUP_DIR

        if not os.path.exists(backup_dir):
            return []

        backups = []
        for filename in os.listdir(backup_dir):
            if filename.startswith(cls.BACKUP_PREFIX) and filename.endswith(".db"):
                backups.append(os.path.join(backup_dir, filename))

        backups.sort(reverse=True)
        return backups
