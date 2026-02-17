# gui/theme.py - ניהול ערכות נושא
"""מנהל ערכות נושא (Dark Mode / Light Mode)"""


class ThemeManager:
    """מנהל ערכות נושא לממשק"""

    LIGHT_THEME = {
        'name': 'light',
        'bg': '#f5f6fa',
        'fg': '#2f3640',
        'card_bg': '#ffffff',
        'card_border': '#dcdde1',
        'button_primary': '#3498db',
        'button_success': '#27ae60',
        'button_warning': '#f39c12',
        'button_danger': '#e74c3c',
        'button_fg': '#ffffff',
        'entry_bg': '#ffffff',
        'entry_fg': '#2f3640',
        'entry_border': '#bdc3c7',
        'tree_bg': '#ffffff',
        'tree_fg': '#2f3640',
        'tree_selected': '#3498db',
        'tree_stripe': '#f8f9fa',
        'header_bg': '#2c3e50',
        'header_fg': '#ffffff',
        'accent': '#3498db',
        'success': '#27ae60',
        'warning': '#f39c12',
        'danger': '#e74c3c',
        'info': '#17a2b8',
        'muted': '#95a5a6'
    }

    DARK_THEME = {
        'name': 'dark',
        'bg': '#1e272e',
        'fg': '#d2dae2',
        'card_bg': '#2d3436',
        'card_border': '#485460',
        'button_primary': '#0984e3',
        'button_success': '#00b894',
        'button_warning': '#fdcb6e',
        'button_danger': '#d63031',
        'button_fg': '#ffffff',
        'entry_bg': '#2d3436',
        'entry_fg': '#d2dae2',
        'entry_border': '#485460',
        'tree_bg': '#2d3436',
        'tree_fg': '#d2dae2',
        'tree_selected': '#0984e3',
        'tree_stripe': '#353b48',
        'header_bg': '#0984e3',
        'header_fg': '#ffffff',
        'accent': '#0984e3',
        'success': '#00b894',
        'warning': '#fdcb6e',
        'danger': '#d63031',
        'info': '#74b9ff',
        'muted': '#636e72'
    }

    def __init__(self):
        """אתחול מנהל ערכות הנושא"""
        self.current_theme = 'light'
        self.colors = self.LIGHT_THEME.copy()

    def toggle(self) -> str:
        """
        החלפת ערכת נושא

        :return: שם ערכת הנושא החדשה
        """
        if self.current_theme == 'light':
            self.current_theme = 'dark'
            self.colors = self.DARK_THEME.copy()
        else:
            self.current_theme = 'light'
            self.colors = self.LIGHT_THEME.copy()
        return self.current_theme

    def get(self, key: str) -> str:
        """
        קבלת צבע מערכת הנושא

        :param key: מפתח הצבע
        :return: קוד הצבע
        """
        return self.colors.get(key, '#ffffff')

    def is_dark(self) -> bool:
        """בדיקה האם במצב כהה"""
        return self.current_theme == 'dark'

    def get_toggle_text(self) -> str:
        """קבלת טקסט לכפתור החלפה"""
        return "מצב בהיר" if self.is_dark() else "מצב כהה"
