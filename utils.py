"""
utils.py - Utility Functions and Helpers
========================================
Reusable utility functions for validation, message dialogs,
date handling, currency formatting, and window management.
"""

import re
from datetime import datetime, date
from tkinter import messagebox

from config import DATE_FORMAT, DISPLAY_DATE_FORMAT, APP_NAME


# ============================================================
# VALIDATION FUNCTIONS
# ============================================================

def validate_amount(amount_str):
    """
    Validate that the given string is a valid positive number.
    Accepts integers and decimals (e.g., '100', '100.50').
    Returns (True, float_value) on success, (False, error_msg) on failure.
    """
    if not amount_str or amount_str.strip() == "":
        return False, "Amount cannot be empty."

    amount_str = amount_str.strip()

    # Check for valid number format (digits with optional one decimal point)
    if not re.match(r'^\d+(\.\d{1,2})?$', amount_str):
        return False, "Invalid amount format. Use numbers only (e.g., 100 or 100.50)."

    try:
        value = float(amount_str)
        if value <= 0:
            return False, "Amount must be greater than zero."
        if value > 99999999.99:
            return False, "Amount is too large. Maximum is 99,999,999.99."
        return True, value
    except ValueError:
        return False, "Invalid amount. Please enter a valid number."


def validate_date(date_str):
    """
    Validate that the given string is a valid date in YYYY-MM-DD format.
    Returns (True, date_object) on success, (False, error_msg) on failure.
    """
    if not date_str or date_str.strip() == "":
        return False, "Date cannot be empty."

    date_str = date_str.strip()

    try:
        parsed_date = datetime.strptime(date_str, DATE_FORMAT).date()
        # Date should not be in the future
        if parsed_date > date.today():
            return False, "Date cannot be in the future."
        # Date should not be older than 10 years
        if parsed_date.year < (date.today().year - 10):
            return False, "Date cannot be older than 10 years."
        return True, parsed_date
    except ValueError:
        return False, f"Invalid date format. Use {DATE_FORMAT} (e.g., 2026-01-15)."


def validate_required_field(value, field_name):
    """
    Validate that a required field is not empty.
    Returns True if valid, error message string if invalid.
    """
    if not value or str(value).strip() == "":
        return f"{field_name} cannot be empty."
    return True


def validate_search_date(date_str):
    """
    Validate date for search functionality. Allows empty strings (meaning 'all dates').
    Returns (True, date_object_or_None) on success, (False, error_msg) on failure.
    """
    if not date_str or date_str.strip() == "":
        return True, None

    return validate_date(date_str)


# ============================================================
# MESSAGE DIALOG HELPERS
# ============================================================

def show_info(message, title=None):
    """Show an information message box."""
    messagebox.showinfo(title or APP_NAME, message)


def show_error(message, title=None):
    """Show an error message box."""
    messagebox.showerror(title or "Error", message)


def show_warning(message, title=None):
    """Show a warning message box."""
    messagebox.showwarning(title or "Warning", message)


def ask_yes_no(message, title=None):
    """Show a yes/no confirmation dialog. Returns True if 'Yes' is clicked."""
    return messagebox.askyesno(title or "Confirm", message)


# ============================================================
# WINDOW MANAGEMENT
# ============================================================

def center_window(window, width, height):
    """
    Center a Tkinter window on the screen.
    """
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


def set_window_icon(window):
    """
    Try to set the application icon. Silently fails if icon not found.
    """
    try:
        window.iconbitmap("assets/icon.ico")
    except Exception:
        pass  # Icon is optional; ignore if not found


# ============================================================
# FORMATTING HELPERS
# ============================================================

def format_currency(amount):
    """
    Format a numeric amount as Indian Rupee currency string.
    Example: 1250.5 -> '₹1,250.50'
    """
    try:
        amount = float(amount)
        if amount == int(amount):
            return f"₹{int(amount):,}"
        return f"₹{amount:,.2f}"
    except (ValueError, TypeError):
        return "₹0"


def get_current_date():
    """Return today's date as a string in DATE_FORMAT."""
    return date.today().strftime(DATE_FORMAT)


def get_current_month():
    """Return the current month and year as a string (e.g., '2026-07')."""
    return date.today().strftime("%Y-%m")


def get_current_year():
    """Return the current year as a string (e.g., '2026')."""
    return str(date.today().year)


def format_display_date(date_str):
    """
    Convert a date string from YYYY-MM-DD to DD-MM-YYYY for display.
    Returns the original string if conversion fails.
    """
    try:
        dt = datetime.strptime(date_str, DATE_FORMAT)
        return dt.strftime(DISPLAY_DATE_FORMAT)
    except (ValueError, TypeError):
        return date_str
