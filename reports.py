"""
reports.py - Monthly Report Module
====================================
Provides the MonthlyReportFrame class that displays comprehensive
monthly expense reports with category-wise breakdown, highest/lowest
expenses, and daily summaries.
"""

import tkinter as tk
from tkinter import ttk
from datetime import date, timedelta
from calendar import month_name

from config import Colors, Fonts
from database import DatabaseManager
from utils import (
    format_currency, format_display_date, get_current_month,
    show_error, show_warning
)


class MonthlyReportFrame:
    """
    Monthly report frame with month selector and comprehensive
    expense analytics including category breakdown, highest/lowest
    expenses, and daily summary.
    """

    def __init__(self, parent, db_manager, dashboard):
        self.parent = parent
        self.db = db_manager
        self.dashboard = dashboard

        self.frame = tk.Frame(parent, bg=Colors.BG_DARK)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        self._build_ui()

    def _build_ui(self):
        """Build the Monthly Report UI."""
        # Header
        header = tk.Frame(self.frame, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header, text="Monthly Report", font=Fonts.TITLE,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT)

        # Month selector
        selector_frame = tk.Frame(header, bg=Colors.BG_DARK)
        selector_frame.pack(side=tk.RIGHT)

        tk.Label(
            selector_frame, text="Select Month:", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT, padx=(0, 10))

        months = self._get_recent_months()
        self.month_var = tk.StringVar(value=get_current_month())
        month_combo = ttk.Combobox(
            selector_frame, textvariable=self.month_var,
            values=months, state="readonly", font=Fonts.BODY, width=15
        )
        month_combo.pack(side=tk.LEFT, padx=(0, 10), ipady=4)

        tk.Button(
            selector_frame, text="Generate Report", font=Fonts.BUTTON,
            bg=Colors.ACCENT, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.ACCENT_DARK, bd=0,
            cursor="hand2", command=self._generate_report
        ).pack(side=tk.LEFT, ipady=4, padx=(0, 10))

        tk.Button(
            selector_frame, text="  Back  ", font=Fonts.BUTTON,
            bg=Colors.PRIMARY, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.PRIMARY_LIGHT, bd=0,
            cursor="hand2", command=lambda: self.dashboard.navigate_to("dashboard_home")
        ).pack(side=tk.LEFT, ipady=4)

        # Scrollable content
        self.content_frame = tk.Frame(self.frame, bg=Colors.BG_DARK)
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        # Generate report on load
        self._generate_report()

    def _get_recent_months(self):
        """Get a list of recent months (last 12) in YYYY-MM format."""
        months = []
        today = date.today()
        for i in range(12):
            year = today.year
            month = today.month - i
            if month <= 0:
                month += 12
                year -= 1
            months.append(f"{year}-{month:02d}")
        return months

    def _format_month_label(self, year_month):
        """Convert YYYY-MM to a readable month label."""
        try:
            year, month = year_month.split("-")
            return f"{month_name[int(month)]} {year}"
        except (ValueError, IndexError):
            return year_month

    def _generate_report(self):
        """Generate and display the report for the selected month."""
        # Clear previous content
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        year_month = self.month_var.get()

        try:
            success, report = self.db.get_monthly_report(year_month)
            if not success:
                show_error(report)
                return

            if report["total_count"] == 0:
                no_data = tk.Label(
                    self.content_frame,
                    text=f"No expenses found for {self._format_month_label(year_month)}",
                    font=Fonts.SUBTITLE, bg=Colors.BG_DARK,
                    fg=Colors.TEXT_SECONDARY
                )
                no_data.pack(expand=True)
                return

            self._display_report(report)

        except Exception as e:
            show_error(f"Failed to generate report: {str(e)}")

    def _display_report(self, report):
        """Display the complete report."""
        # Create a canvas with scrollbar for long content
        canvas = tk.Canvas(self.content_frame, bg=Colors.BG_DARK, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.content_frame, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg=Colors.BG_DARK)

        scrollable.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Report title
        tk.Label(
            scrollable,
            text=f"Report for {self._format_month_label(report['year_month'])}",
            font=Fonts.SUBTITLE, bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 15))

        # Summary cards
        self._build_report_summary(scrollable, report)

        # Two-column layout for details
        details_frame = tk.Frame(scrollable, bg=Colors.BG_DARK)
        details_frame.pack(fill=tk.X, pady=(15, 0))

        # Left: Category breakdown
        self._build_category_table(details_frame, report)

        # Right: Highest/Lowest
        self._build_high_low_section(details_frame, report)

        # Daily breakdown
        self._build_daily_table(scrollable, report)

    def _build_report_summary(self, parent, report):
        """Build the summary cards for the report."""
        cards_frame = tk.Frame(parent, bg=Colors.BG_DARK)
        cards_frame.pack(fill=tk.X, pady=(0, 15))

        avg = report["total_amount"] / report["total_count"] if report["total_count"] > 0 else 0

        card_data = [
            ("Total Expenses", format_currency(report["total_amount"]),
             Colors.CARD_TOTAL),
            ("Total Transactions", str(report["total_count"]),
             Colors.CARD_TODAY),
            ("Average per Expense", format_currency(avg),
             Colors.CARD_MONTHLY),
        ]

        for title, value, color in card_data:
            card = tk.Frame(cards_frame, bg=color, height=100)
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
            card.pack_propagate(False)

            tk.Label(
                card, text=title, font=Fonts.CARD_TITLE,
                bg=color, fg=Colors.TEXT_LIGHT
            ).pack(anchor="w", padx=15, pady=(12, 0))

            tk.Label(
                card, text=value, font=Fonts.CARD_VALUE,
                bg=color, fg=Colors.TEXT_LIGHT
            ).pack(anchor="w", padx=15, pady=(5, 10))

    def _build_category_table(self, parent, report):
        """Build the category-wise breakdown table."""
        cat_frame = tk.Frame(parent, bg=Colors.BG_LIGHT)
        cat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        tk.Label(
            cat_frame, text="Category-wise Breakdown", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 10))

        columns = ("Category", "Total", "Count", "Percentage")
        tree_frame = tk.Frame(cat_frame, bg=Colors.BG_LIGHT)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        style = ttk.Style()
        style.configure("ReportCat.Treeview",
                         background=Colors.BG_LIGHT,
                         foreground=Colors.TEXT_PRIMARY,
                         rowheight=32, font=Fonts.BODY,
                         fieldbackground=Colors.BG_LIGHT)
        style.configure("ReportCat.Treeview.Heading",
                         font=Fonts.SUBHEADING,
                         background=Colors.PRIMARY,
                         foreground=Colors.TEXT_LIGHT)

        tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings",
            style="ReportCat.Treeview", height=10
        )

        for col, w in zip(columns, [140, 120, 80, 100]):
            tree.heading(col, text=col, anchor="w")
            tree.column(col, width=w, anchor="w")

        tree.pack(fill=tk.BOTH, expand=True)

        for cat in report["category_wise"]:
            pct = (float(cat["total"]) / report["total_amount"] * 100) if report["total_amount"] > 0 else 0
            tree.insert("", tk.END, values=(
                cat["category"],
                format_currency(float(cat["total"])),
                cat["count"],
                f"{pct:.1f}%"
            ))

    def _build_high_low_section(self, parent, report):
        """Build the highest and lowest expense details."""
        hl_frame = tk.Frame(parent, bg=Colors.BG_LIGHT, width=320)
        hl_frame.pack(side=tk.RIGHT, fill=tk.Y)
        hl_frame.pack_propagate(False)

        tk.Label(
            hl_frame, text="Highlights", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 10))

        # Highest expense
        tk.Label(
            hl_frame, text="Highest Expense", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.SUCCESS, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(5, 0))

        if report["highest_expense"]:
            he = report["highest_expense"]
            details = [
                f"Amount: {format_currency(float(he['amount']))}",
                f"Category: {he['category']}",
                f"Date: {format_display_date(str(he['expense_date']))}",
                f"Payment: {he['payment_mode']}",
            ]
            for detail in details:
                tk.Label(
                    hl_frame, text=detail, font=Fonts.SMALL,
                    bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
                ).pack(fill=tk.X, padx=20)

            if he.get("description"):
                tk.Label(
                    hl_frame, text=f"Note: {he['description'][:40]}",
                    font=Fonts.SMALL, bg=Colors.BG_LIGHT,
                    fg=Colors.TEXT_SECONDARY, anchor="w"
                ).pack(fill=tk.X, padx=20)
        else:
            tk.Label(
                hl_frame, text="No data", font=Fonts.SMALL,
                bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY, anchor="w"
            ).pack(fill=tk.X, padx=20)

        # Separator
        ttk.Separator(hl_frame, orient="horizontal").pack(fill=tk.X, padx=15, pady=10)

        # Lowest expense
        tk.Label(
            hl_frame, text="Lowest Expense", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.DANGER, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(5, 0))

        if report["lowest_expense"]:
            le = report["lowest_expense"]
            details = [
                f"Amount: {format_currency(float(le['amount']))}",
                f"Category: {le['category']}",
                f"Date: {format_display_date(str(le['expense_date']))}",
                f"Payment: {le['payment_mode']}",
            ]
            for detail in details:
                tk.Label(
                    hl_frame, text=detail, font=Fonts.SMALL,
                    bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
                ).pack(fill=tk.X, padx=20)

            if le.get("description"):
                tk.Label(
                    hl_frame, text=f"Note: {le['description'][:40]}",
                    font=Fonts.SMALL, bg=Colors.BG_LIGHT,
                    fg=Colors.TEXT_SECONDARY, anchor="w"
                ).pack(fill=tk.X, padx=20)
        else:
            tk.Label(
                hl_frame, text="No data", font=Fonts.SMALL,
                bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY, anchor="w"
            ).pack(fill=tk.X, padx=20)

    def _build_daily_table(self, parent, report):
        """Build the daily breakdown table."""
        daily_card = tk.Frame(parent, bg=Colors.BG_LIGHT)
        daily_card.pack(fill=tk.X, pady=(15, 0))

        tk.Label(
            daily_card, text="Daily Breakdown", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 10))

        columns = ("Date", "Day", "Total")
        tree_frame = tk.Frame(daily_card, bg=Colors.BG_LIGHT)
        tree_frame.pack(fill=tk.X, padx=15, pady=(0, 15))

        style = ttk.Style()
        style.configure("ReportDaily.Treeview",
                         background=Colors.BG_LIGHT,
                         foreground=Colors.TEXT_PRIMARY,
                         rowheight=30, font=Fonts.BODY,
                         fieldbackground=Colors.BG_LIGHT)
        style.configure("ReportDaily.Treeview.Heading",
                         font=Fonts.SUBHEADING,
                         background=Colors.PRIMARY,
                         foreground=Colors.TEXT_LIGHT)

        tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings",
            style="ReportDaily.Treeview", height=min(len(report["daily_breakdown"]), 10)
        )

        tree.heading("Date", text="Date")
        tree.heading("Day", text="Day")
        tree.heading("Total", text="Total")
        tree.column("Date", width=150)
        tree.column("Day", width=150)
        tree.column("Total", width=150)

        tree.pack(fill=tk.X)

        days = ["Monday", "Tuesday", "Wednesday", "Thursday",
                "Friday", "Saturday", "Sunday"]

        for entry in report["daily_breakdown"]:
            try:
                d = entry["expense_date"]
                if hasattr(d, 'weekday'):
                    day_name = days[d.weekday()]
                else:
                    from datetime import datetime as dt
                    day_name = days[dt.strptime(str(d), "%Y-%m-%d").weekday()]
            except Exception:
                day_name = "-"

            tree.insert("", tk.END, values=(
                format_display_date(str(entry["expense_date"])),
                day_name,
                format_currency(float(entry["total"]))
            ))
