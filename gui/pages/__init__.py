# gui/pages/__init__.py - עמודי הממשק
"""עמודי הממשק השונים"""

from gui.pages.main_menu import MainMenuPage
from gui.pages.books import BooksPage
from gui.pages.members import MembersPage
from gui.pages.loans import LoansPage
from gui.pages.reports import ReportsPage
from gui.pages.welcome import WelcomePage
from gui.pages.guest_books import GuestBooksPage

__all__ = [
    'MainMenuPage', 'BooksPage', 'MembersPage', 'LoansPage', 'ReportsPage',
    'WelcomePage', 'GuestBooksPage'
]
