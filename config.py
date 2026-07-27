"""
config.py - Application Configuration and Constants
====================================================
Central configuration file for the Expense Tracker application.
All constants, database settings, UI themes, and default values are defined here.
"""


# ============================================================
# APPLICATION SETTINGS
# ============================================================
APP_NAME = "Expense Tracker"
APP_VERSION = "1.0.0"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
WINDOW_MIN_WIDTH = 1000
WINDOW_MIN_HEIGHT = 600


# ============================================================
# DATABASE SETTINGS
# ============================================================
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "#arsh@123",
    "database": "expense_tracker_db",
    "charset": "utf8mb4",
    "autocommit": True,
}


# ============================================================
# DEFAULT LOGIN CREDENTIALS
# ============================================================
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"


# ============================================================
# COLOR PALETTE — Modern Professional Theme
# ============================================================
class Colors:
    # Primary
    PRIMARY = "#2C3E50"
    PRIMARY_LIGHT = "#34495E"
    PRIMARY_DARK = "#1A252F"

    # Accent
    ACCENT = "#3498DB"
    ACCENT_LIGHT = "#5DADE2"
    ACCENT_DARK = "#2E86C1"

    # Success / Warning / Danger
    SUCCESS = "#27AE60"
    SUCCESS_LIGHT = "#2ECC71"
    WARNING = "#F39C12"
    WARNING_LIGHT = "#F5B041"
    DANGER = "#E74C3C"
    DANGER_LIGHT = "#EC7063"

    # Backgrounds
    BG_DARK = "#ECF0F1"
    BG_LIGHT = "#FFFFFF"
    BG_SIDEBAR = "#2C3E50"
    BG_CARD = "#FFFFFF"

    # Text
    TEXT_PRIMARY = "#2C3E50"
    TEXT_SECONDARY = "#7F8C8D"
    TEXT_LIGHT = "#FFFFFF"
    TEXT_DARK = "#1A252F"

    # Borders & Misc
    BORDER = "#BDC3C7"
    BORDER_LIGHT = "#D5DBDB"
    ENTRY_BG = "#F8F9FA"
    HOVER = "#EBF5FB"
    SELECTED = "#D6EAF8"

    # Card-specific colors
    CARD_TOTAL = "#3498DB"
    CARD_TODAY = "#27AE60"
    CARD_MONTHLY = "#F39C12"


# ============================================================
# FONTS
# ============================================================
class Fonts:
    TITLE = ("Segoe UI", 24, "bold")
    SUBTITLE = ("Segoe UI", 16, "bold")
    HEADING = ("Segoe UI", 14, "bold")
    SUBHEADING = ("Segoe UI", 12, "bold")
    BODY = ("Segoe UI", 11)
    BODY_BOLD = ("Segoe UI", 11, "bold")
    SMALL = ("Segoe UI", 10)
    SMALL_BOLD = ("Segoe UI", 10, "bold")
    BUTTON = ("Segoe UI", 11, "bold")
    CARD_TITLE = ("Segoe UI", 10)
    CARD_VALUE = ("Segoe UI", 22, "bold")
    LOGIN_TITLE = ("Segoe UI", 28, "bold")
    LOGIN_SUBTITLE = ("Segoe UI", 12)


# ============================================================
# EXPENSE CATEGORIES
# ============================================================
CATEGORIES = [
    "Food",
    "Shopping",
    "Petrol",
    "Travel",
    "Electricity",
    "Internet",
    "Rent",
    "Medical",
    "Entertainment",
    "Other",
]


# ============================================================
# PAYMENT MODES
# ============================================================
PAYMENT_MODES = [
    "Cash",
    "UPI",
    "Debit Card",
    "Credit Card",
    "Net Banking",
]


# ============================================================
# DATE FORMAT
# ============================================================
DATE_FORMAT = "%Y-%m-%d"
DISPLAY_DATE_FORMAT = "%d-%m-%Y"
