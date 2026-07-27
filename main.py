"""
main.py - Application Entry Point
===================================
Main entry point for the Expense Tracker application.
Creates the root window, initializes the login system,
and transitions to the dashboard on successful authentication.

Usage:
    python main.py
"""

import sys
import tkinter as tk
from tkinter import messagebox

from config import APP_NAME, Colors


def on_login_success(root, user_info, db_manager):
    """
    Callback function executed after successful login.
    Destroys the login window content and initializes the Dashboard.

    Args:
        root: The Tk root window (reused for dashboard).
        user_info: Dict containing logged-in user details.
        db_manager: Active DatabaseManager instance.
    """
    try:
        # Clear the login window contents
        for widget in root.winfo_children():
            widget.destroy()

        # Import and initialize Dashboard
        from dashboard import Dashboard
        Dashboard(root, user_info, db_manager)

    except Exception as e:
        messagebox.showerror("Fatal Error", f"Failed to load dashboard:\n{str(e)}")
        root.destroy()
        sys.exit(1)


def main():
    """
    Main function to start the Expense Tracker application.
    Creates the root Tk window and initializes the login screen.
    """
    try:
        # Create root window
        root = tk.Tk()
        root.configure(bg=Colors.BG_DARK)

        # Set window title
        root.title(f"{APP_NAME}")

        # Try to set window icon
        try:
            root.iconbitmap("assets/icon.ico")
        except Exception:
            pass  # Icon is optional

        # Prevent window from being resized too small during login
        root.minsize(900, 550)

        # Initialize Login Window
        from login import LoginWindow
        login = LoginWindow(root, on_login_success)

        # Start the main event loop
        root.mainloop()

    except KeyboardInterrupt:
        print("\nApplication closed by user.")
        sys.exit(0)
    except Exception as e:
        try:
            messagebox.showerror(
                "Fatal Error",
                f"Application failed to start:\n{str(e)}\n\n"
                "Please check:\n"
                "1. MySQL server is running\n"
                "2. mysql-connector-python is installed\n"
                "3. Python 3.7+ is being used"
            )
        except Exception:
            print(f"Fatal Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
