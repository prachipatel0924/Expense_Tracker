"""
dashboard.py - Dashboard Module
================================
Main application shell with sidebar navigation, summary cards,
and dynamic content area. All other modules render inside the content area.
"""

import tkinter as tk
from tkinter import ttk

from config import Colors, Fonts, APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT
from database import DatabaseManager
from utils import format_currency, center_window


class Dashboard:
    """
    Main application dashboard with sidebar navigation and content area.
    Manages frame switching and provides the layout for all other modules.
    """

    def __init__(self, root, user_info, db_manager):
        """
        Initialize the dashboard.

        Args:
            root: The Tk root window.
            user_info: Dict with 'username', 'full_name' etc.
            db_manager: Active DatabaseManager instance.
        """
        self.root = root
        self.user_info = user_info
        self.db = db_manager
        self.current_frame = None
        self.nav_buttons = {}

        self._setup_window()
        self._build_layout()
        self._show_dashboard_home()

    def _setup_window(self):
        """Configure the main application window."""
        self.root.title(f"{APP_NAME} - Dashboard")
        self.root.configure(bg=Colors.BG_DARK)
        center_window(self.root, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.root.minsize(1000, 600)

        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_layout(self):
        """Build the sidebar + content area layout."""
        # Sidebar
        self.sidebar = tk.Frame(
            self.root, bg=Colors.BG_SIDEBAR, width=250
        )
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # Content area
        self.content_area = tk.Frame(
            self.root, bg=Colors.BG_DARK
        )
        self.content_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self._build_sidebar()

    def _build_sidebar(self):
        """Build the sidebar with logo, navigation, and user info."""
        # App Logo Section
        logo_frame = tk.Frame(self.sidebar, bg=Colors.BG_SIDEBAR)
        logo_frame.pack(fill=tk.X, pady=(20, 10), padx=15)

        # Logo circle
        logo_circle = tk.Canvas(
            logo_frame, width=50, height=50,
            bg=Colors.ACCENT, highlightthickness=0
        )
        logo_circle.pack(side=tk.LEFT, padx=(0, 10))

        # Center the text in canvas
        logo_circle.create_text(
            25, 25, text="ET", font=("Segoe UI", 18, "bold"),
            fill=Colors.TEXT_LIGHT
        )

        tk.Label(
            logo_frame, text="Expense\nTracker", font=Fonts.SUBHEADING,
            bg=Colors.BG_SIDEBAR, fg=Colors.TEXT_LIGHT, justify=tk.LEFT
        ).pack(side=tk.LEFT)

        # Divider
        ttk.Separator(self.sidebar, orient="horizontal").pack(
            fill=tk.X, padx=15, pady=10
        )

        # Navigation Label
        tk.Label(
            self.sidebar, text="NAVIGATION", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_SIDEBAR, fg=Colors.TEXT_SECONDARY, anchor="w"
        ).pack(fill=tk.X, padx=20, pady=(5, 10))

        # Navigation Buttons
        nav_items = [
            ("Dashboard", "dashboard_home", "📊"),
            ("Add Expense", "add_expense", "➕"),
            ("View Expenses", "view_expenses", "📋"),
            ("Search Expense", "search_expense", "🔍"),
            ("Monthly Report", "monthly_report", "📈"),
            ("Categories", "categories", "🏷️"),
            ("Payment Modes", "payment_modes", "💳"),
        ]

        for label, key, icon in nav_items:
            btn = self._create_nav_button(label, key, icon)
            self.nav_buttons[key] = btn

        # Spacer
        tk.Frame(self.sidebar, bg=Colors.BG_SIDEBAR).pack(
            fill=tk.BOTH, expand=True
        )

        # User Info Section
        user_frame = tk.Frame(self.sidebar, bg=Colors.PRIMARY_DARK)
        user_frame.pack(fill=tk.X, side=tk.BOTTOM)

        user_info_frame = tk.Frame(user_frame, bg=Colors.PRIMARY_DARK)
        user_info_frame.pack(fill=tk.X, padx=15, pady=10)

        # User avatar placeholder
        avatar = tk.Canvas(
            user_info_frame, width=36, height=36,
            bg=Colors.ACCENT, highlightthickness=0
        )
        avatar.pack(side=tk.LEFT, padx=(0, 10))

        avatar.create_text(
            18, 18, text="A", font=("Segoe UI", 14, "bold"),
            fill=Colors.TEXT_LIGHT
        )

        user_details = tk.Frame(user_info_frame, bg=Colors.PRIMARY_DARK)
        user_details.pack(side=tk.LEFT, fill=tk.X, expand=True)

        display_name = self.user_info.get("full_name", "Admin")
        tk.Label(
            user_details, text=display_name, font=Fonts.SMALL_BOLD,
            bg=Colors.PRIMARY_DARK, fg=Colors.TEXT_LIGHT, anchor="w"
        ).pack(fill=tk.X)

        tk.Label(
            user_details, text="Administrator", font=("Segoe UI", 9),
            bg=Colors.PRIMARY_DARK, fg=Colors.TEXT_SECONDARY, anchor="w"
        ).pack(fill=tk.X)

        # Logout Button
        logout_btn = tk.Button(
            user_frame, text="Sign Out", font=Fonts.SMALL_BOLD,
            bg=Colors.DANGER, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.DANGER_LIGHT,
            activeforeground=Colors.TEXT_LIGHT,
            bd=0, cursor="hand2", command=self._handle_logout
        )
        logout_btn.pack(fill=tk.X, padx=15, pady=(0, 10), ipady=4)

    def _create_nav_button(self, label, key, icon=""):
        """Create a single navigation button in the sidebar."""
        btn_frame = tk.Frame(self.sidebar, bg=Colors.BG_SIDEBAR)
        btn_frame.pack(fill=tk.X, padx=10, pady=2)

        btn = tk.Button(
            btn_frame,
            text=f"  {icon}  {label}",
            font=Fonts.BODY,
            bg=Colors.BG_SIDEBAR,
            fg=Colors.TEXT_LIGHT,
            activebackground=Colors.PRIMARY_LIGHT,
            activeforeground=Colors.TEXT_LIGHT,
            bd=0,
            anchor="w",
            cursor="hand2",
            padx=10,
            pady=8,
            command=lambda k=key, l=label: self._on_nav_click(k, l)
        )
        btn.pack(fill=tk.X)

        # Hover effects
        btn.bind("<Enter>", lambda e, b=btn: b.config(bg=Colors.PRIMARY_LIGHT))
        btn.bind("<Leave>", lambda e, b=btn, k=key:
                 b.config(bg=Colors.ACCENT if self._is_active(k) else Colors.BG_SIDEBAR))

        return btn

    def _is_active(self, key):
        """Check if a navigation key is currently active."""
        try:
            return self.nav_buttons[key].cget("bg") == Colors.ACCENT
        except Exception:
            return False

    def _on_nav_click(self, key, label):
        """Handle navigation button click."""
        # Update button states
        for k, btn in self.nav_buttons.items():
            btn.config(bg=Colors.ACCENT if k == key else Colors.BG_SIDEBAR)

        # Show the appropriate frame
        self._show_frame(key)

    def _show_frame(self, key):
        """
        Show the appropriate content frame based on navigation key.
        Other modules register their frames here.
        """
        if self.current_frame:
            try:
                if hasattr(self.current_frame, 'frame'):
                    self.current_frame.frame.destroy()
                elif hasattr(self.current_frame, 'destroy'):
                    self.current_frame.destroy()
            except Exception:
                pass
            self.current_frame = None

        if key == "dashboard_home":
            self._show_dashboard_home()
        elif key == "add_expense":
            self._show_add_expense()
        elif key == "view_expenses":
            self._show_view_expenses()
        elif key == "search_expense":
            self._show_search_expense()
        elif key == "monthly_report":
            self._show_monthly_report()
        elif key == "categories":
            self._show_categories()
        elif key == "payment_modes":
            self._show_payment_modes()

    def navigate_to(self, key):
        """Programmatic navigation to a specific frame."""
        self._on_nav_click(key, key)

    # ============================================================
    # CONTENT FRAME BUILDERS
    # ============================================================

    def _show_dashboard_home(self):
        """Display the main dashboard with summary cards."""
        frame = tk.Frame(self.content_area, bg=Colors.BG_DARK)
        frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)
        self.current_frame = frame

        # Header
        header = tk.Frame(frame, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header, text="Dashboard", font=Fonts.TITLE,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT)

        # Refresh button
        refresh_btn = tk.Button(
            header, text="↻ Refresh", font=Fonts.SMALL_BOLD,
            bg=Colors.ACCENT, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.ACCENT_DARK, bd=0,
            cursor="hand2",             command=lambda: self.navigate_to("dashboard_home")
        )
        refresh_btn.pack(side=tk.RIGHT, ipady=4, ipadx=10)

        # Summary Cards
        self._build_summary_cards(frame)

        # Recent Expenses Table
        self._build_recent_expenses(frame)

    def _build_summary_cards(self, parent):
        """Build the summary statistics cards."""
        cards_frame = tk.Frame(parent, bg=Colors.BG_DARK)
        cards_frame.pack(fill=tk.X, pady=(0, 20))

        # Fetch data
        success, summary = self.db.get_dashboard_summary()
        if not success:
            summary = {
                "total_expense": 0, "today_expense": 0,
                "monthly_expense": 0, "total_transactions": 0
            }

        # Card configurations
        card_data = [
            ("Total Expense", format_currency(summary["total_expense"]),
             Colors.CARD_TOTAL, "All Time"),
            ("Today's Expense", format_currency(summary["today_expense"]),
             Colors.CARD_TODAY, "Today"),
            ("Monthly Expense", format_currency(summary["monthly_expense"]),
             Colors.CARD_MONTHLY, "This Month"),
            ("Transactions", str(summary["total_transactions"]),
             Colors.PRIMARY, "Total Count"),
        ]

        for i, (title, value, color, subtitle) in enumerate(card_data):
            self._create_summary_card(cards_frame, title, value, color, subtitle, i)

    def _create_summary_card(self, parent, title, value, color, subtitle, col):
        """Create a single summary card."""
        card_width = 240
        card = tk.Frame(parent, bg=color, width=card_width, height=130)
        card.pack(side=tk.LEFT, padx=(0, 15), fill=tk.Y, expand=True)
        card.pack_propagate(False)

        # Title
        tk.Label(
            card, text=title, font=Fonts.CARD_TITLE,
            bg=color, fg=Colors.TEXT_LIGHT
        ).pack(anchor="w", padx=15, pady=(12, 0))

        # Value
        tk.Label(
            card, text=value, font=Fonts.CARD_VALUE,
            bg=color, fg=Colors.TEXT_LIGHT
        ).pack(anchor="w", padx=15, pady=(5, 0))

        # Subtitle
        tk.Label(
            card, text=subtitle, font=Fonts.SMALL,
            bg=color, fg=Colors.TEXT_LIGHT
        ).pack(anchor="w", padx=15, pady=(0, 10))

    def _build_recent_expenses(self, parent):
        """Build the recent expenses table."""
        table_frame = tk.Frame(parent, bg=Colors.BG_LIGHT, relief="flat")
        table_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        tk.Label(
            table_frame, text="Recent Expenses", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 10))

        # Treeview
        columns = ("ID", "Date", "Category", "Amount", "Payment", "Description")
        tree_frame = tk.Frame(table_frame, bg=Colors.BG_LIGHT)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        style = ttk.Style()
        style.configure("Dashboard.Treeview",
                         background=Colors.BG_LIGHT,
                         foreground=Colors.TEXT_PRIMARY,
                         rowheight=35,
                         fieldbackground=Colors.BG_LIGHT,
                         font=Fonts.BODY)
        style.configure("Dashboard.Treeview.Heading",
                         font=Fonts.SUBHEADING,
                         background=Colors.PRIMARY,
                         foreground=Colors.TEXT_LIGHT)
        style.map("Dashboard.Treeview",
                   background=[("selected", Colors.SELECTED)],
                   foreground=[("selected", Colors.TEXT_PRIMARY)])

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings",
            yscrollcommand=scrollbar.set, style="Dashboard.Treeview"
        )
        scrollbar.config(command=tree.yview)

        # Column headings and widths
        widths = [60, 100, 120, 100, 100, 200]
        for col, width in zip(columns, widths):
            tree.heading(col, text=col, anchor="w")
            tree.column(col, width=width, minwidth=50, anchor="w")

        tree.pack(fill=tk.BOTH, expand=True)

        # Fetch and display recent expenses
        success, expenses = self.db.get_all_expenses()
        if success and expenses:
            for exp in expenses[:10]:  # Show last 10
                from utils import format_display_date
                tree.insert("", tk.END, values=(
                    exp["expense_id"],
                    format_display_date(str(exp["expense_date"])),
                    exp["category"],
                    format_currency(exp["amount"]),
                    exp["payment_mode"],
                    (exp["description"] or "")[:50]
                ))

    # ============================================================
    # CONTENT DELEGATES (loaded from other modules)
    # ============================================================

    def _show_add_expense(self):
        """Load the Add Expense frame."""
        from expense import AddExpenseFrame
        self.current_frame = AddExpenseFrame(self.content_area, self.db, self)

    def _show_view_expenses(self):
        """Load the View Expenses frame."""
        from expense import ViewExpensesFrame
        self.current_frame = ViewExpensesFrame(self.content_area, self.db, self)

    def _show_search_expense(self):
        """Load the Search Expense frame."""
        from expense import SearchExpenseFrame
        self.current_frame = SearchExpenseFrame(self.content_area, self.db, self)

    def _show_monthly_report(self):
        """Load the Monthly Report frame."""
        from reports import MonthlyReportFrame
        self.current_frame = MonthlyReportFrame(self.content_area, self.db, self)

    def _show_categories(self):
        """Load the Categories management frame."""
        from expense import CategoryManagementFrame
        self.current_frame = CategoryManagementFrame(self.content_area, self.db, self)

    def _show_payment_modes(self):
        """Load the Payment Modes management frame."""
        from expense import PaymentModeManagementFrame
        self.current_frame = PaymentModeManagementFrame(self.content_area, self.db, self)

    # ============================================================
    # LOGOUT
    # ============================================================

    def _handle_logout(self):
        """Handle user logout."""
        from utils import ask_yes_no
        if ask_yes_no("Are you sure you want to sign out?"):
            self.db.disconnect()
            self.root.destroy()
            # Restart the application
            from main import main
            main()

    def _on_close(self):
        """Handle window close event."""
        from utils import ask_yes_no
        if ask_yes_no("Are you sure you want to exit?"):
            self.db.disconnect()
            self.root.destroy()
