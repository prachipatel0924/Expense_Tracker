"""
login.py - Login System Module
================================
Provides the LoginWindow class with a professional split-panel login UI.
Handles user authentication, database initialization, and session management.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from config import Colors, Fonts, APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT
from database import DatabaseManager
from utils import center_window, show_error, show_info


class LoginWindow:
    """
    Login window with a modern split-panel design.
    Left panel: branding and app info.
    Right panel: login form with username, password, and login button.
    """

    def __init__(self, root, on_success_callback):
        """
        Initialize the login window.

        Args:
            root: The main Tk root window.
            on_success_callback: Function to call after successful login.
                                 Receives (root, user_info, db_manager).
        """
        self.root = root
        self.on_success = on_success_callback
        self.db = DatabaseManager()
        self.show_password = False

        self._setup_window()
        self._build_ui()
        self._initialize_database()

    def _setup_window(self):
        """Configure the main window for login."""
        self.root.title(f"{APP_NAME} - Login")
        self.root.configure(bg=Colors.BG_LIGHT)
        center_window(self.root, 900, 550)
        self.root.resizable(False, False)

    def _build_ui(self):
        """Build the complete login UI."""
        # Main container
        self.main_frame = tk.Frame(self.root, bg=Colors.BG_LIGHT)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self._build_left_panel()
        self._build_right_panel()

    def _build_left_panel(self):
        """Build the left branding panel."""
        left = tk.Frame(self.main_frame, bg=Colors.PRIMARY, width=400)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        left.pack_propagate(False)

        # Branding content
        content = tk.Frame(left, bg=Colors.PRIMARY)
        content.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # App icon placeholder
        icon_frame = tk.Frame(content, bg=Colors.ACCENT, width=80, height=80)
        icon_frame.pack(pady=(0, 20))
        icon_frame.pack_propagate(False)

        icon_label = tk.Label(
            icon_frame, text="ET", font=("Segoe UI", 30, "bold"),
            bg=Colors.ACCENT, fg=Colors.TEXT_LIGHT
        )
        icon_label.pack(expand=True)

        # App name
        tk.Label(
            content, text="Expense Tracker", font=("Segoe UI", 26, "bold"),
            bg=Colors.PRIMARY, fg=Colors.TEXT_LIGHT
        ).pack(pady=(0, 10))

        # Tagline
        tk.Label(
            content, text="Smart Financial Management", font=("Segoe UI", 12),
            bg=Colors.PRIMARY, fg=Colors.ACCENT_LIGHT
        ).pack(pady=(0, 30))

        # Features list
        features = [
            "Track Daily Expenses",
            "Generate Monthly Reports",
            "Category-wise Analysis",
            "Secure Login System",
        ]
        for feature in features:
            feat_frame = tk.Frame(content, bg=Colors.PRIMARY)
            feat_frame.pack(pady=3)

            tk.Label(
                feat_frame, text="  ✓  ", font=Fonts.BODY,
                bg=Colors.PRIMARY, fg=Colors.SUCCESS_LIGHT
            ).pack(side=tk.LEFT)

            tk.Label(
                feat_frame, text=feature, font=Fonts.BODY,
                bg=Colors.PRIMARY, fg=Colors.TEXT_LIGHT
            ).pack(side=tk.LEFT)

        # Version
        tk.Label(
            content, text="Version 1.0.0", font=Fonts.SMALL,
            bg=Colors.PRIMARY, fg=Colors.TEXT_SECONDARY
        ).pack(side=tk.BOTTOM, pady=(40, 0))

    def _build_right_panel(self):
        """Build the right login form panel."""
        right = tk.Frame(self.main_frame, bg=Colors.BG_LIGHT, width=500)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        right.pack_propagate(False)

        # Form container (centered)
        form = tk.Frame(right, bg=Colors.BG_LIGHT)
        form.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Welcome text
        tk.Label(
            form, text="Welcome Back!", font=Fonts.LOGIN_TITLE,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY
        ).pack(pady=(0, 5))

        tk.Label(
            form, text="Sign in to your account", font=Fonts.LOGIN_SUBTITLE,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY
        ).pack(pady=(0, 30))

        # Username field
        tk.Label(
            form, text="Username", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, pady=(0, 5))

        self.username_entry = ttk.Entry(
            form, font=Fonts.BODY, width=35
        )
        self.username_entry.pack(pady=(0, 15), ipady=8)
        self.username_entry.insert(0, "admin")

        # Password field
        tk.Label(
            form, text="Password", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, pady=(0, 5))

        pw_frame = tk.Frame(form, bg=Colors.BG_LIGHT)
        pw_frame.pack(fill=tk.X, pady=(0, 5))

        self.password_entry = ttk.Entry(
            pw_frame, font=Fonts.BODY, show="*", width=28
        )
        self.password_entry.pack(side=tk.LEFT, ipady=8)
        self.password_entry.insert(0, "admin123")

        self.toggle_btn = tk.Button(
            pw_frame, text="Show", font=Fonts.SMALL,
            bg=Colors.BG_LIGHT, fg=Colors.ACCENT, bd=0,
            cursor="hand2", command=self._toggle_password
        )
        self.toggle_btn.pack(side=tk.RIGHT, padx=(5, 0))

        # Login button
        self.login_btn = tk.Button(
            form, text="Sign In", font=Fonts.BUTTON,
            bg=Colors.ACCENT, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.ACCENT_DARK,
            activeforeground=Colors.TEXT_LIGHT,
            bd=0, cursor="hand2", width=30,
            command=self._handle_login
        )
        self.login_btn.pack(pady=(20, 10), ipady=8)

        # Status label
        self.status_label = tk.Label(
            form, text="", font=Fonts.SMALL,
            bg=Colors.BG_LIGHT, fg=Colors.DANGER
        )
        self.status_label.pack(pady=(5, 0))

        # Keyboard binding
        self.root.bind("<Return>", lambda event: self._handle_login())
        self.root.bind("<Escape>", lambda event: self.root.destroy())

        # Focus on username
        self.username_entry.focus_set()

    def _toggle_password(self):
        """Toggle password visibility."""
        if self.show_password:
            self.password_entry.config(show="*")
            self.toggle_btn.config(text="Show")
            self.show_password = False
        else:
            self.password_entry.config(show="")
            self.toggle_btn.config(text="Hide")
            self.show_password = True

    def _initialize_database(self):
        """Initialize the database and create tables on first run."""
        self.status_label.config(text="Connecting to database...", fg=Colors.WARNING)
        self.root.update()

        success, message = self.db.initialize_database()

        if success:
            self.status_label.config(text="", fg=Colors.SUCCESS)
        else:
            self.status_label.config(
                text=f"Database Error: {message}", fg=Colors.DANGER
            )
            self.login_btn.config(state="disabled")

    def _handle_login(self):
        """Validate credentials and handle login."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        # Validate empty fields
        if not username:
            self.status_label.config(text="Please enter your username.", fg=Colors.DANGER)
            self.username_entry.focus_set()
            return

        if not password:
            self.status_label.config(text="Please enter your password.", fg=Colors.DANGER)
            self.password_entry.focus_set()
            return

        # Disable button during authentication
        self.login_btn.config(state="disabled", text="Signing In...")
        self.status_label.config(text="Authenticating...", fg=Colors.WARNING)
        self.root.update()

        try:
            success, result = self.db.validate_login(username, password)

            if success:
                self.root.unbind("<Return>")
                self.root.unbind("<Escape>")
                self.status_label.config(text="Login successful!", fg=Colors.SUCCESS)
                self.root.update()

                # Short delay for visual feedback
                self.root.after(500, lambda: self.on_success(
                    self.root, result, self.db
                ))
            else:
                self.status_label.config(text=result, fg=Colors.DANGER)
                self.login_btn.config(state="normal", text="Sign In")
                self.password_entry.delete(0, tk.END)
                self.password_entry.focus_set()

        except Exception as e:
            self.status_label.config(
                text=f"Error: {str(e)}", fg=Colors.DANGER
            )
            self.login_btn.config(state="normal", text="Sign In")

    def destroy(self):
        """Clean up resources."""
        try:
            self.db.disconnect()
        except Exception:
            pass
