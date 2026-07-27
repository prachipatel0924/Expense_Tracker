"""
expense.py - Expense Management Module
=======================================
Contains all expense-related UI frames:
- AddExpenseFrame: Form to add new expenses
- ViewExpensesFrame: Treeview with all expenses, sorting, and actions
- SearchExpenseFrame: Search by date, category, or ID
- UpdateExpenseFrame: Edit existing expenses
- CategoryManagementFrame: Manage expense categories
- PaymentModeManagementFrame: Manage payment modes

Each frame is a tk.Frame subclass that renders inside the dashboard's content area.
"""

import tkinter as tk
from tkinter import ttk
from datetime import date

from config import Colors, Fonts, CATEGORIES, PAYMENT_MODES, DATE_FORMAT
from utils import (
    validate_amount, validate_date, validate_required_field,
    show_info, show_error, show_warning, ask_yes_no,
    format_currency, get_current_date, format_display_date
)


# ============================================================
# SHARED STYLE CONFIGURATION
# ============================================================

def _configure_treeview_style(style_name="Expense.Treeview"):
    """Configure a consistent Treeview style for expense tables."""
    style = ttk.Style()
    style.configure(style_name,
                     background=Colors.BG_LIGHT,
                     foreground=Colors.TEXT_PRIMARY,
                     rowheight=35,
                     fieldbackground=Colors.BG_LIGHT,
                     font=Fonts.BODY)
    style.configure(f"{style_name}.Heading",
                     font=Fonts.SUBHEADING,
                     background=Colors.PRIMARY,
                     foreground=Colors.TEXT_LIGHT)
    style.map(style_name,
               background=[("selected", Colors.SELECTED)],
               foreground=[("selected", Colors.TEXT_PRIMARY)])
    return style_name


# ============================================================
# ADD EXPENSE FRAME
# ============================================================

class AddExpenseFrame:
    """
    Form frame for adding new expenses.
    Fields: Date, Category, Amount, Payment Mode, Description.
    Buttons: Save, Reset, Back.
    """

    def __init__(self, parent, db_manager, dashboard):
        self.parent = parent
        self.db = db_manager
        self.dashboard = dashboard

        self.frame = tk.Frame(parent, bg=Colors.BG_DARK)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        self._build_ui()

    def _build_ui(self):
        """Build the Add Expense form UI."""
        # Header
        header = tk.Frame(self.frame, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header, text="Add New Expense", font=Fonts.TITLE,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT)

        # Form card
        form_card = tk.Frame(self.frame, bg=Colors.BG_LIGHT, relief="flat")
        form_card.pack(fill=tk.X, pady=(0, 20))

        form_inner = tk.Frame(form_card, bg=Colors.BG_LIGHT)
        form_inner.pack(padx=30, pady=25)

        # Date
        tk.Label(
            form_inner, text="Date (YYYY-MM-DD) *", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.date_var = tk.StringVar(value=get_current_date())
        self.date_entry = ttk.Entry(
            form_inner, textvariable=self.date_var, font=Fonts.BODY, width=30
        )
        self.date_entry.grid(row=1, column=0, sticky="w", ipady=6, padx=(0, 30))

        # Category
        tk.Label(
            form_inner, text="Category *", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=0, column=1, sticky="w", pady=(0, 5))

        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(
            form_inner, textvariable=self.category_var,
            values=CATEGORIES, state="readonly", font=Fonts.BODY, width=28
        )
        self.category_combo.grid(row=1, column=1, sticky="w", ipady=6, padx=(0, 30))

        # Amount
        tk.Label(
            form_inner, text="Amount (₹) *", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=0, column=2, sticky="w", pady=(0, 5))

        self.amount_var = tk.StringVar()
        self.amount_entry = ttk.Entry(
            form_inner, textvariable=self.amount_var, font=Fonts.BODY, width=30
        )
        self.amount_entry.grid(row=1, column=2, sticky="w", ipady=6, padx=(0, 30))

        # Payment Mode
        tk.Label(
            form_inner, text="Payment Mode *", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=2, column=0, sticky="w", pady=(15, 5))

        self.payment_var = tk.StringVar()
        self.payment_combo = ttk.Combobox(
            form_inner, textvariable=self.payment_var,
            values=PAYMENT_MODES, state="readonly", font=Fonts.BODY, width=28
        )
        self.payment_combo.grid(row=3, column=0, sticky="w", ipady=6, padx=(0, 30))

        # Description
        tk.Label(
            form_inner, text="Description", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=2, column=1, columnspan=2, sticky="w", pady=(15, 5))

        self.desc_var = tk.StringVar()
        self.desc_entry = ttk.Entry(
            form_inner, textvariable=self.desc_var, font=Fonts.BODY, width=50
        )
        self.desc_entry.grid(row=3, column=1, columnspan=2, sticky="w", ipady=6)

        # Status label
        self.status_label = tk.Label(
            form_inner, text="", font=Fonts.SMALL,
            bg=Colors.BG_LIGHT, fg=Colors.DANGER
        )
        self.status_label.grid(row=4, column=0, columnspan=3, sticky="w", pady=(15, 0))

        # Buttons
        btn_frame = tk.Frame(self.frame, bg=Colors.BG_DARK)
        btn_frame.pack(fill=tk.X)

        tk.Button(
            btn_frame, text="  Save Expense  ", font=Fonts.BUTTON,
            bg=Colors.SUCCESS, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.SUCCESS_LIGHT, bd=0,
            cursor="hand2", command=self._save_expense
        ).pack(side=tk.LEFT, ipady=8, padx=(0, 10))

        tk.Button(
            btn_frame, text="  Reset  ", font=Fonts.BUTTON,
            bg=Colors.WARNING, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.WARNING_LIGHT, bd=0,
            cursor="hand2", command=self._reset_form
        ).pack(side=tk.LEFT, ipady=8, padx=(0, 10))

        tk.Button(
            btn_frame, text="  Back to Dashboard  ", font=Fonts.BUTTON,
            bg=Colors.PRIMARY, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.PRIMARY_LIGHT, bd=0,
            cursor="hand2", command=lambda: self.dashboard.navigate_to("dashboard_home")
        ).pack(side=tk.LEFT, ipady=8)

    def _save_expense(self):
        """Validate and save the expense to the database."""
        # Get values
        exp_date = self.date_var.get().strip()
        category = self.category_var.get()
        amount_str = self.amount_var.get().strip()
        payment = self.payment_var.get()
        description = self.desc_var.get().strip()

        # Validate date
        valid, result = validate_date(exp_date)
        if not valid:
            self.status_label.config(text=result, fg=Colors.DANGER)
            return

        # Validate category
        msg = validate_required_field(category, "Category")
        if msg is not True:
            self.status_label.config(text=msg, fg=Colors.DANGER)
            return

        # Validate amount
        valid, result = validate_amount(amount_str)
        if not valid:
            self.status_label.config(text=result, fg=Colors.DANGER)
            return
        amount = result

        # Validate payment mode
        msg = validate_required_field(payment, "Payment Mode")
        if msg is not True:
            self.status_label.config(text=msg, fg=Colors.DANGER)
            return

        # Save to database
        try:
            success, result = self.db.add_expense(
                exp_date, category, amount, payment, description
            )
            if success:
                show_info(f"Expense of {format_currency(amount)} added successfully!\n\n"
                         f"Expense ID: {result}")
                self._reset_form()
                self.dashboard.navigate_to("dashboard_home")
            else:
                self.status_label.config(text=result, fg=Colors.DANGER)
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}", fg=Colors.DANGER)

    def _reset_form(self):
        """Reset all form fields to default values."""
        self.date_var.set(get_current_date())
        self.category_var.set("")
        self.amount_var.set("")
        self.payment_var.set("")
        self.desc_var.set("")
        self.status_label.config(text="")


# ============================================================
# VIEW EXPENSES FRAME
# ============================================================

class ViewExpensesFrame:
    """
    Treeview frame showing all expenses with sorting,
    scrollbar, and action buttons (Update/Delete).
    """

    def __init__(self, parent, db_manager, dashboard):
        self.parent = parent
        self.db = db_manager
        self.dashboard = dashboard
        self.sort_reverse = {}

        self.frame = tk.Frame(parent, bg=Colors.BG_DARK)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        self._build_ui()

    def _build_ui(self):
        """Build the View Expenses UI."""
        # Header
        header = tk.Frame(self.frame, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header, text="View All Expenses", font=Fonts.TITLE,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT)

        tk.Button(
            header, text="↻ Refresh", font=Fonts.SMALL_BOLD,
            bg=Colors.ACCENT, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.ACCENT_DARK, bd=0,
            cursor="hand2", command=self._refresh_data
        ).pack(side=tk.RIGHT, ipady=4, ipadx=10)

        # Table card
        table_card = tk.Frame(self.frame, bg=Colors.BG_LIGHT)
        table_card.pack(fill=tk.BOTH, expand=True)

        # Treeview
        columns = ("ID", "Date", "Category", "Amount", "Payment", "Description")
        tree_frame = tk.Frame(table_card, bg=Colors.BG_LIGHT)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        style_name = _configure_treeview_style("View.Treeview")

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings",
            yscrollcommand=scrollbar.set, style=style_name, selectmode="browse"
        )
        scrollbar.config(command=self.tree.yview)

        # Column setup with sorting
        widths = [70, 110, 130, 110, 110, 250]
        for col, width in zip(columns, widths):
            self.tree.heading(
                col, text=f" {col} ↕ ", anchor="w",
                command=lambda c=col: self._sort_column(c)
            )
            self.tree.column(col, width=width, minwidth=50, anchor="w")

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Action buttons
        btn_frame = tk.Frame(self.frame, bg=Colors.BG_DARK)
        btn_frame.pack(fill=tk.X, pady=(15, 0))

        tk.Button(
            btn_frame, text="  Update Selected  ", font=Fonts.BUTTON,
            bg=Colors.WARNING, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.WARNING_LIGHT, bd=0,
            cursor="hand2", command=self._update_selected
        ).pack(side=tk.LEFT, ipady=8, padx=(0, 10))

        tk.Button(
            btn_frame, text="  Delete Selected  ", font=Fonts.BUTTON,
            bg=Colors.DANGER, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.DANGER_LIGHT, bd=0,
            cursor="hand2", command=self._delete_selected
        ).pack(side=tk.LEFT, ipady=8, padx=(0, 10))

        tk.Button(
            btn_frame, text="  Back to Dashboard  ", font=Fonts.BUTTON,
            bg=Colors.PRIMARY, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.PRIMARY_LIGHT, bd=0,
            cursor="hand2", command=lambda: self.dashboard.navigate_to("dashboard_home")
        ).pack(side=tk.LEFT, ipady=8)

        # Total label
        self.total_label = tk.Label(
            btn_frame, text="Total: ₹0", font=Fonts.BODY_BOLD,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        )
        self.total_label.pack(side=tk.RIGHT, padx=10)

        # Load data
        self._load_data()

    def _load_data(self):
        """Fetch and display all expenses."""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)

        success, expenses = self.db.get_all_expenses()
        total = 0

        if success and expenses:
            for exp in expenses:
                amount = float(exp["amount"])
                total += amount
                self.tree.insert("", tk.END, values=(
                    exp["expense_id"],
                    format_display_date(str(exp["expense_date"])),
                    exp["category"],
                    format_currency(amount),
                    exp["payment_mode"],
                    (exp["description"] or "")[:60]
                ))

        self.total_label.config(text=f"Total: {format_currency(total)}")

    def _sort_column(self, col):
        """Sort treeview by clicked column."""
        data = [
            (self.tree.set(item, col), item)
            for item in self.tree.get_children("")
        ]

        reverse = self.sort_reverse.get(col, False)
        data.sort(reverse=reverse)
        self.sort_reverse[col] = not reverse

        for index, (val, item) in enumerate(data):
            self.tree.move(item, "", index)

    def _get_selected_id(self):
        """Get the expense ID of the selected row."""
        selected = self.tree.selection()
        if not selected:
            show_warning("Please select an expense first.")
            return None
        item = self.tree.item(selected[0])
        return item["values"][0]

    def _update_selected(self):
        """Open update form for the selected expense."""
        exp_id = self._get_selected_id()
        if exp_id is None:
            return

        # Fetch expense data
        success, expense = self.db.get_expense_by_id(exp_id)
        if not success:
            show_error(expense)
            return

        self.frame.destroy()
        self.dashboard.current_frame = UpdateExpenseFrame(self.parent, self.db, self.dashboard, expense)

    def _delete_selected(self):
        """Delete the selected expense with confirmation."""
        exp_id = self._get_selected_id()
        if exp_id is None:
            return

        # Get expense details for confirmation
        success, expense = self.db.get_expense_by_id(exp_id)
        if not success:
            show_error(expense)
            return

        confirm = ask_yes_no(
            f"Are you sure you want to delete this expense?\n\n"
            f"ID: {expense['expense_id']}\n"
            f"Date: {format_display_date(str(expense['expense_date']))}\n"
            f"Category: {expense['category']}\n"
            f"Amount: {format_currency(expense['amount'])}\n\n"
            f"This action cannot be undone."
        )

        if confirm:
            success, message = self.db.delete_expense(exp_id)
            if success:
                show_info(message)
                self._load_data()
            else:
                show_error(message)

    def _refresh_data(self):
        """Refresh the table data."""
        self._load_data()


# ============================================================
# UPDATE EXPENSE FRAME
# ============================================================

class UpdateExpenseFrame:
    """
    Form frame for updating an existing expense.
    Pre-populated with the expense data.
    """

    def __init__(self, parent, db_manager, dashboard, expense_data):
        self.parent = parent
        self.db = db_manager
        self.dashboard = dashboard
        self.expense_data = expense_data

        self.frame = tk.Frame(parent, bg=Colors.BG_DARK)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        self._build_ui()

    def _build_ui(self):
        """Build the Update Expense form UI."""
        exp = self.expense_data

        # Header
        header = tk.Frame(self.frame, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header, text=f"Update Expense #{exp['expense_id']}", font=Fonts.TITLE,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT)

        # Form card
        form_card = tk.Frame(self.frame, bg=Colors.BG_LIGHT, relief="flat")
        form_card.pack(fill=tk.X, pady=(0, 20))

        form_inner = tk.Frame(form_card, bg=Colors.BG_LIGHT)
        form_inner.pack(padx=30, pady=25)

        # Date
        tk.Label(
            form_inner, text="Date (YYYY-MM-DD) *", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.date_var = tk.StringVar(value=str(exp["expense_date"]))
        self.date_entry = ttk.Entry(
            form_inner, textvariable=self.date_var, font=Fonts.BODY, width=30
        )
        self.date_entry.grid(row=1, column=0, sticky="w", ipady=6, padx=(0, 30))

        # Category
        tk.Label(
            form_inner, text="Category *", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=0, column=1, sticky="w", pady=(0, 5))

        self.category_var = tk.StringVar(value=exp["category"])
        self.category_combo = ttk.Combobox(
            form_inner, textvariable=self.category_var,
            values=CATEGORIES, state="readonly", font=Fonts.BODY, width=28
        )
        self.category_combo.grid(row=1, column=1, sticky="w", ipady=6, padx=(0, 30))

        # Amount
        tk.Label(
            form_inner, text="Amount (₹) *", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=0, column=2, sticky="w", pady=(0, 5))

        self.amount_var = tk.StringVar(value=str(exp["amount"]))
        self.amount_entry = ttk.Entry(
            form_inner, textvariable=self.amount_var, font=Fonts.BODY, width=30
        )
        self.amount_entry.grid(row=1, column=2, sticky="w", ipady=6, padx=(0, 30))

        # Payment Mode
        tk.Label(
            form_inner, text="Payment Mode *", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=2, column=0, sticky="w", pady=(15, 5))

        self.payment_var = tk.StringVar(value=exp["payment_mode"])
        self.payment_combo = ttk.Combobox(
            form_inner, textvariable=self.payment_var,
            values=PAYMENT_MODES, state="readonly", font=Fonts.BODY, width=28
        )
        self.payment_combo.grid(row=3, column=0, sticky="w", ipady=6, padx=(0, 30))

        # Description
        tk.Label(
            form_inner, text="Description", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).grid(row=2, column=1, columnspan=2, sticky="w", pady=(15, 5))

        self.desc_var = tk.StringVar(value=exp.get("description", ""))
        self.desc_entry = ttk.Entry(
            form_inner, textvariable=self.desc_var, font=Fonts.BODY, width=50
        )
        self.desc_entry.grid(row=3, column=1, columnspan=2, sticky="w", ipady=6)

        # Status label
        self.status_label = tk.Label(
            form_inner, text="", font=Fonts.SMALL,
            bg=Colors.BG_LIGHT, fg=Colors.DANGER
        )
        self.status_label.grid(row=4, column=0, columnspan=3, sticky="w", pady=(15, 0))

        # Buttons
        btn_frame = tk.Frame(self.frame, bg=Colors.BG_DARK)
        btn_frame.pack(fill=tk.X)

        tk.Button(
            btn_frame, text="  Update Expense  ", font=Fonts.BUTTON,
            bg=Colors.SUCCESS, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.SUCCESS_LIGHT, bd=0,
            cursor="hand2", command=self._update_expense
        ).pack(side=tk.LEFT, ipady=8, padx=(0, 10))

        tk.Button(
            btn_frame, text="  Cancel  ", font=Fonts.BUTTON,
            bg=Colors.PRIMARY, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.PRIMARY_LIGHT, bd=0,
            cursor="hand2", command=lambda: self.dashboard.navigate_to("view_expenses")
        ).pack(side=tk.LEFT, ipady=8)

    def _update_expense(self):
        """Validate and update the expense."""
        exp_id = self.expense_data["expense_id"]
        exp_date = self.date_var.get().strip()
        category = self.category_var.get()
        amount_str = self.amount_var.get().strip()
        payment = self.payment_var.get()
        description = self.desc_var.get().strip()

        # Validate
        valid, result = validate_date(exp_date)
        if not valid:
            self.status_label.config(text=result, fg=Colors.DANGER)
            return

        msg = validate_required_field(category, "Category")
        if msg is not True:
            self.status_label.config(text=msg, fg=Colors.DANGER)
            return

        valid, result = validate_amount(amount_str)
        if not valid:
            self.status_label.config(text=result, fg=Colors.DANGER)
            return
        amount = result

        msg = validate_required_field(payment, "Payment Mode")
        if msg is not True:
            self.status_label.config(text=msg, fg=Colors.DANGER)
            return

        # Update in database
        try:
            success, message = self.db.update_expense(
                exp_id, exp_date, category, amount, payment, description
            )
            if success:
                show_info(f"Expense #{exp_id} updated successfully!")
                self.dashboard.navigate_to("view_expenses")
            else:
                self.status_label.config(text=message, fg=Colors.DANGER)
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}", fg=Colors.DANGER)


# ============================================================
# SEARCH EXPENSE FRAME
# ============================================================

class SearchExpenseFrame:
    """
    Search frame with search-by options (Date, Category, ID)
    and a results Treeview.
    """

    def __init__(self, parent, db_manager, dashboard):
        self.parent = parent
        self.db = db_manager
        self.dashboard = dashboard

        self.frame = tk.Frame(parent, bg=Colors.BG_DARK)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        self._build_ui()

    def _build_ui(self):
        """Build the Search Expense UI."""
        # Header
        header = tk.Frame(self.frame, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header, text="Search Expenses", font=Fonts.TITLE,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT)

        # Search card
        search_card = tk.Frame(self.frame, bg=Colors.BG_LIGHT)
        search_card.pack(fill=tk.X, pady=(0, 20))

        search_inner = tk.Frame(search_card, bg=Colors.BG_LIGHT)
        search_inner.pack(padx=20, pady=15)

        # Search By
        tk.Label(
            search_inner, text="Search By:", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.search_by_var = tk.StringVar(value="date")
        search_options = ttk.Combobox(
            search_inner, textvariable=self.search_by_var,
            values=["date", "category", "expense_id"],
            state="readonly", font=Fonts.BODY, width=15
        )
        search_options.pack(side=tk.LEFT, padx=(0, 15), ipady=4)

        # Search Value
        tk.Label(
            search_inner, text="Value:", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(
            search_inner, textvariable=self.search_var, font=Fonts.BODY, width=30
        )
        self.search_entry.pack(side=tk.LEFT, padx=(0, 15), ipady=4)

        # Hint label
        self.hint_label = tk.Label(
            search_inner, text="(YYYY-MM-DD)", font=Fonts.SMALL,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY
        )
        self.hint_label.pack(side=tk.LEFT, padx=(0, 15))

        # Update hint when search_by changes
        self.search_by_var.trace_add("write", self._update_hint)

        # Search button
        tk.Button(
            search_inner, text="Search", font=Fonts.BUTTON,
            bg=Colors.ACCENT, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.ACCENT_DARK, bd=0,
            cursor="hand2", command=self._perform_search
        ).pack(side=tk.LEFT, ipady=4, padx=(0, 10))

        # Clear button
        tk.Button(
            search_inner, text="Clear", font=Fonts.BUTTON,
            bg=Colors.TEXT_SECONDARY, fg=Colors.TEXT_LIGHT,
            bd=0, cursor="hand2", command=self._clear_search
        ).pack(side=tk.LEFT, ipady=4)

        # Results
        self._build_results_table()

    def _update_hint(self, *args):
        """Update the hint text based on search criteria."""
        search_by = self.search_by_var.get()
        hints = {
            "date": "(YYYY-MM-DD)",
            "category": "(e.g., Food, Shopping)",
            "expense_id": "(e.g., 1, 2, 3)"
        }
        self.hint_label.config(text=hints.get(search_by, ""))

    def _build_results_table(self):
        """Build the search results Treeview."""
        table_card = tk.Frame(self.frame, bg=Colors.BG_LIGHT)
        table_card.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            table_card, text="Search Results", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 5))

        columns = ("ID", "Date", "Category", "Amount", "Payment", "Description")
        tree_frame = tk.Frame(table_card, bg=Colors.BG_LIGHT)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        style_name = _configure_treeview_style("Search.Treeview")

        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings",
            yscrollcommand=scrollbar.set, style=style_name, selectmode="browse"
        )
        scrollbar.config(command=self.tree.yview)

        widths = [70, 110, 130, 110, 110, 250]
        for col, width in zip(columns, widths):
            self.tree.heading(col, text=col, anchor="w")
            self.tree.column(col, width=width, minwidth=50, anchor="w")

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Result count
        self.count_label = tk.Label(
            table_card, text="Enter search criteria and click Search",
            font=Fonts.SMALL, bg=Colors.BG_LIGHT, fg=Colors.TEXT_SECONDARY
        )
        self.count_label.pack(padx=15, pady=(0, 10), anchor="w")

    def _perform_search(self):
        """Execute the search query."""
        search_by = self.search_by_var.get()
        search_val = self.search_var.get().strip()

        if not search_val:
            show_warning("Please enter a search value.")
            return

        # Validate search value
        if search_by == "date":
            valid, result = validate_date(search_val)
            if not valid:
                show_error(result)
                return
            search_val = str(result)
        elif search_by == "expense_id":
            try:
                int(search_val)
            except ValueError:
                show_error("Expense ID must be a number.")
                return

        # Clear previous results
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            success, results = self.db.search_expenses(search_by, search_val)
            if success:
                for exp in results:
                    self.tree.insert("", tk.END, values=(
                        exp["expense_id"],
                        format_display_date(str(exp["expense_date"])),
                        exp["category"],
                        format_currency(float(exp["amount"])),
                        exp["payment_mode"],
                        (exp.get("description") or "")[:60]
                    ))
                self.count_label.config(
                    text=f"Found {len(results)} expense(s)"
                )
            else:
                show_error(results)
        except Exception as e:
            show_error(f"Search error: {str(e)}")

    def _clear_search(self):
        """Clear search fields and results."""
        self.search_var.set("")
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.count_label.config(text="Enter search criteria and click Search")


# ============================================================
# CATEGORY MANAGEMENT FRAME
# ============================================================

class CategoryManagementFrame:
    """
    Frame for managing expense categories.
    View, add, and delete categories.
    """

    def __init__(self, parent, db_manager, dashboard):
        self.parent = parent
        self.db = db_manager
        self.dashboard = dashboard

        self.frame = tk.Frame(parent, bg=Colors.BG_DARK)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        self._build_ui()

    def _build_ui(self):
        """Build the Category Management UI."""
        # Header
        header = tk.Frame(self.frame, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header, text="Manage Categories", font=Fonts.TITLE,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT)

        # Two-column layout
        content = tk.Frame(self.frame, bg=Colors.BG_DARK)
        content.pack(fill=tk.BOTH, expand=True)

        # Left: Category list
        list_card = tk.Frame(content, bg=Colors.BG_LIGHT)
        list_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        tk.Label(
            list_card, text="Current Categories", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 10))

        list_frame = tk.Frame(list_card, bg=Colors.BG_LIGHT)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.category_list = tk.Listbox(
            list_frame, font=Fonts.BODY, height=15,
            selectbackground=Colors.SELECTED, selectmode=tk.SINGLE,
            yscrollcommand=scrollbar.set, bd=0, highlightthickness=1,
            highlightcolor=Colors.ACCENT
        )
        self.category_list.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.category_list.yview)

        # Delete button under list
        tk.Button(
            list_card, text="  Delete Selected Category  ", font=Fonts.BUTTON,
            bg=Colors.DANGER, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.DANGER_LIGHT, bd=0,
            cursor="hand2", command=self._delete_category
        ).pack(pady=(0, 15), ipady=6)

        # Right: Add new category
        add_card = tk.Frame(content, bg=Colors.BG_LIGHT, width=350)
        add_card.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        add_card.pack_propagate(False)

        tk.Label(
            add_card, text="Add New Category", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 10))

        tk.Label(
            add_card, text="Category Name:", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(10, 5))

        self.new_category_var = tk.StringVar()
        ttk.Entry(
            add_card, textvariable=self.new_category_var,
            font=Fonts.BODY, width=30
        ).pack(padx=15, ipady=6, fill=tk.X)

        self.status_label = tk.Label(
            add_card, text="", font=Fonts.SMALL,
            bg=Colors.BG_LIGHT, fg=Colors.DANGER
        )
        self.status_label.pack(padx=15, pady=(10, 0), anchor="w")

        tk.Button(
            add_card, text="  Add Category  ", font=Fonts.BUTTON,
            bg=Colors.SUCCESS, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.SUCCESS_LIGHT, bd=0,
            cursor="hand2", command=self._add_category
        ).pack(padx=15, pady=15, ipady=6, anchor="w")

        # Back button
        tk.Button(
            add_card, text="  Back to Dashboard  ", font=Fonts.BUTTON,
            bg=Colors.PRIMARY, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.PRIMARY_LIGHT, bd=0,
            cursor="hand2", command=lambda: self.dashboard.navigate_to("dashboard_home")
        ).pack(padx=15, pady=(0, 15), ipady=6, anchor="w")

        # Load categories
        self._load_categories()

    def _load_categories(self):
        """Fetch and display all categories."""
        self.category_list.delete(0, tk.END)
        try:
            success, categories = self.db.get_categories()
            if success:
                for cat in categories:
                    self.category_list.insert(tk.END, f"  {cat}")
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}", fg=Colors.DANGER)

    def _add_category(self):
        """Add a new category."""
        name = self.new_category_var.get().strip()
        if not name:
            self.status_label.config(text="Please enter a category name.", fg=Colors.DANGER)
            return

        try:
            success, message = self.db.add_category(name)
            if success:
                show_info(message)
                self.new_category_var.set("")
                self.status_label.config(text="", fg=Colors.DANGER)
                self._load_categories()
            else:
                self.status_label.config(text=message, fg=Colors.DANGER)
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}", fg=Colors.DANGER)

    def _delete_category(self):
        """Delete the selected category."""
        selection = self.category_list.curselection()
        if not selection:
            show_warning("Please select a category to delete.")
            return

        name = self.category_list.get(selection[0]).strip()

        if ask_yes_no(f"Delete category '{name}'?\n\nThis cannot be undone."):
            try:
                success, message = self.db.delete_category(name)
                if success:
                    show_info(message)
                    self._load_categories()
                else:
                    show_error(message)
            except Exception as e:
                show_error(f"Error: {str(e)}")


# ============================================================
# PAYMENT MODE MANAGEMENT FRAME
# ============================================================

class PaymentModeManagementFrame:
    """
    Frame for managing payment modes.
    View, add, and delete payment modes.
    """

    def __init__(self, parent, db_manager, dashboard):
        self.parent = parent
        self.db = db_manager
        self.dashboard = dashboard

        self.frame = tk.Frame(parent, bg=Colors.BG_DARK)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

        self._build_ui()

    def _build_ui(self):
        """Build the Payment Mode Management UI."""
        # Header
        header = tk.Frame(self.frame, bg=Colors.BG_DARK)
        header.pack(fill=tk.X, pady=(0, 20))

        tk.Label(
            header, text="Manage Payment Modes", font=Fonts.TITLE,
            bg=Colors.BG_DARK, fg=Colors.TEXT_PRIMARY
        ).pack(side=tk.LEFT)

        # Two-column layout
        content = tk.Frame(self.frame, bg=Colors.BG_DARK)
        content.pack(fill=tk.BOTH, expand=True)

        # Left: Payment mode list
        list_card = tk.Frame(content, bg=Colors.BG_LIGHT)
        list_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        tk.Label(
            list_card, text="Current Payment Modes", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 10))

        list_frame = tk.Frame(list_card, bg=Colors.BG_LIGHT)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.mode_list = tk.Listbox(
            list_frame, font=Fonts.BODY, height=15,
            selectbackground=Colors.SELECTED, selectmode=tk.SINGLE,
            yscrollcommand=scrollbar.set, bd=0, highlightthickness=1,
            highlightcolor=Colors.ACCENT
        )
        self.mode_list.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.mode_list.yview)

        tk.Button(
            list_card, text="  Delete Selected Mode  ", font=Fonts.BUTTON,
            bg=Colors.DANGER, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.DANGER_LIGHT, bd=0,
            cursor="hand2", command=self._delete_mode
        ).pack(pady=(0, 15), ipady=6)

        # Right: Add new payment mode
        add_card = tk.Frame(content, bg=Colors.BG_LIGHT, width=350)
        add_card.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        add_card.pack_propagate(False)

        tk.Label(
            add_card, text="Add New Payment Mode", font=Fonts.HEADING,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(15, 10))

        tk.Label(
            add_card, text="Mode Name:", font=Fonts.SMALL_BOLD,
            bg=Colors.BG_LIGHT, fg=Colors.TEXT_PRIMARY, anchor="w"
        ).pack(fill=tk.X, padx=15, pady=(10, 5))

        self.new_mode_var = tk.StringVar()
        ttk.Entry(
            add_card, textvariable=self.new_mode_var,
            font=Fonts.BODY, width=30
        ).pack(padx=15, ipady=6, fill=tk.X)

        self.status_label = tk.Label(
            add_card, text="", font=Fonts.SMALL,
            bg=Colors.BG_LIGHT, fg=Colors.DANGER
        )
        self.status_label.pack(padx=15, pady=(10, 0), anchor="w")

        tk.Button(
            add_card, text="  Add Payment Mode  ", font=Fonts.BUTTON,
            bg=Colors.SUCCESS, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.SUCCESS_LIGHT, bd=0,
            cursor="hand2", command=self._add_mode
        ).pack(padx=15, pady=15, ipady=6, anchor="w")

        tk.Button(
            add_card, text="  Back to Dashboard  ", font=Fonts.BUTTON,
            bg=Colors.PRIMARY, fg=Colors.TEXT_LIGHT,
            activebackground=Colors.PRIMARY_LIGHT, bd=0,
            cursor="hand2", command=lambda: self.dashboard.navigate_to("dashboard_home")
        ).pack(padx=15, pady=(0, 15), ipady=6, anchor="w")

        # Load payment modes
        self._load_modes()

    def _load_modes(self):
        """Fetch and display all payment modes."""
        self.mode_list.delete(0, tk.END)
        try:
            success, modes = self.db.get_payment_modes()
            if success:
                for mode in modes:
                    self.mode_list.insert(tk.END, f"  {mode}")
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}", fg=Colors.DANGER)

    def _add_mode(self):
        """Add a new payment mode."""
        name = self.new_mode_var.get().strip()
        if not name:
            self.status_label.config(
                text="Please enter a payment mode name.", fg=Colors.DANGER
            )
            return

        try:
            success, message = self.db.add_payment_mode(name)
            if success:
                show_info(message)
                self.new_mode_var.set("")
                self.status_label.config(text="", fg=Colors.DANGER)
                self._load_modes()
            else:
                self.status_label.config(text=message, fg=Colors.DANGER)
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}", fg=Colors.DANGER)

    def _delete_mode(self):
        """Delete the selected payment mode."""
        selection = self.mode_list.curselection()
        if not selection:
            show_warning("Please select a payment mode to delete.")
            return

        name = self.mode_list.get(selection[0]).strip()

        if ask_yes_no(f"Delete payment mode '{name}'?\n\nThis cannot be undone."):
            try:
                success, message = self.db.delete_payment_mode(name)
                if success:
                    show_info(message)
                    self._load_modes()
                else:
                    show_error(message)
            except Exception as e:
                show_error(f"Error: {str(e)}")
