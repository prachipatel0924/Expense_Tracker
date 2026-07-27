"""
database.py - Database Connection and Operations
=================================================
Handles all MySQL database operations for the Expense Tracker.
Uses mysql-connector-python with parameterized queries for security.
Provides the DatabaseManager class with full CRUD operations.
"""

import mysql.connector
from mysql.connector import Error

from config import DB_CONFIG, CATEGORIES, PAYMENT_MODES, DEFAULT_USERNAME, DEFAULT_PASSWORD
from utils import get_current_date, get_current_month


class DatabaseManager:
    """
    Manages all database connections and operations.
    Uses a single persistent connection pattern with auto-reconnect.
    """

    def __init__(self):
        """Initialize DatabaseManager with no active connection."""
        self.connection = None
        self.cursor = None

    # ============================================================
    # CONNECTION MANAGEMENT
    # ============================================================

    def connect(self):
        """
        Establish a connection to the MySQL database.
        Returns (True, 'Connected') on success, (False, error_msg) on failure.
        """
        try:
            if self.connection and self.connection.is_connected():
                return True, "Already connected."

            self.connection = mysql.connector.connect(**DB_CONFIG)
            self.cursor = self.connection.cursor(dictionary=True)

            # Enable foreign key checks
            self.cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

            return True, "Connected to database successfully."
        except Error as e:
            self.connection = None
            self.cursor = None
            return False, f"Database connection failed: {str(e)}"
        except Exception as e:
            self.connection = None
            self.cursor = None
            return False, f"Unexpected error connecting to database: {str(e)}"

    def disconnect(self):
        """Close the database connection and cursor safely."""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection and self.connection.is_connected():
                self.connection.close()
        except Error:
            pass
        finally:
            self.cursor = None
            self.connection = None

    def is_connected(self):
        """Check if the database connection is alive."""
        try:
            if self.connection and self.connection.is_connected():
                return True
        except Error:
            pass
        return False

    def _ensure_connection(self):
        """
        Ensure an active connection exists. Reconnect if necessary.
        Returns True if connection is available, False otherwise.
        """
        if not self.is_connected():
            success, msg = self.connect()
            return success
        return True

    def _execute(self, query, params=None, fetch=False, fetchone=False, commit=False):
        """
        Generic query executor with error handling.

        Args:
            query: SQL query string
            params: Tuple of parameters for parameterized query
            fetch: If True, fetch all results
            fetchone: If True, fetch single result
            commit: If True, commit the transaction

        Returns:
            Success: query result(s) or True
            Failure: raises Exception with error message
        """
        if not self._ensure_connection():
            raise Exception("Cannot connect to database. Please check MySQL server.")

        try:
            self.cursor.execute(query, params or ())

            if commit:
                self.connection.commit()
                return True
            if fetch:
                return self.cursor.fetchall()
            if fetchone:
                return self.cursor.fetchone()
            return True

        except Error as e:
            try:
                self.connection.rollback()
            except Error:
                pass
            raise Exception(f"Database error: {str(e)}")

    # ============================================================
    # DATABASE INITIALIZATION
    # ============================================================

    def initialize_database(self):
        """
        Create the database and all required tables if they don't exist.
        Also inserts default categories, payment modes, and admin user.
        Returns (True, message) or (False, error_message).
        """
        try:
            # Connect without specifying database first
            temp_config = {k: v for k, v in DB_CONFIG.items() if k != "database"}
            temp_conn = mysql.connector.connect(**temp_config)
            temp_cursor = temp_conn.cursor()

            # Create database
            db_name = DB_CONFIG["database"]
            temp_cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            temp_cursor.close()
            temp_conn.close()

            # Now connect to the created database
            if not self._ensure_connection():
                return False, "Failed to connect to database."

            # Create tables
            self._create_tables()

            # Insert default data
            self._insert_default_data()

            return True, "Database initialized successfully."

        except Error as e:
            return False, f"Database initialization failed: {str(e)}"
        except Exception as e:
            return False, f"Unexpected error during initialization: {str(e)}"

    def _create_tables(self):
        """Create all required tables with proper constraints."""

        # Users table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                full_name VARCHAR(100) NOT NULL DEFAULT 'Administrator',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
        """)

        # Categories table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                category_id INT AUTO_INCREMENT PRIMARY KEY,
                category_name VARCHAR(50) NOT NULL UNIQUE,
                is_active TINYINT(1) NOT NULL DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
        """)

        # Payment modes table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS payment_modes (
                mode_id INT AUTO_INCREMENT PRIMARY KEY,
                mode_name VARCHAR(50) NOT NULL UNIQUE,
                is_active TINYINT(1) NOT NULL DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
        """)

        # Expenses table
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                expense_id INT AUTO_INCREMENT PRIMARY KEY,
                expense_date DATE NOT NULL,
                category VARCHAR(50) NOT NULL,
                amount DECIMAL(12, 2) NOT NULL,
                payment_mode VARCHAR(50) NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_expense_date (expense_date),
                INDEX idx_category (category),
                INDEX idx_payment_mode (payment_mode)
            ) ENGINE=InnoDB
        """)

        self.connection.commit()

    def _insert_default_data(self):
        """Insert default categories, payment modes, and admin user if not present."""

        # Insert default categories
        for category in CATEGORIES:
            self.cursor.execute(
                "INSERT IGNORE INTO categories (category_name) VALUES (%s)",
                (category,)
            )

        # Insert default payment modes
        for mode in PAYMENT_MODES:
            self.cursor.execute(
                "INSERT IGNORE INTO payment_modes (mode_name) VALUES (%s)",
                (mode,)
            )

        # Insert default admin user
        self.cursor.execute(
            "INSERT IGNORE INTO users (username, password, full_name) VALUES (%s, %s, %s)",
            (DEFAULT_USERNAME, DEFAULT_PASSWORD, "Administrator")
        )

        self.connection.commit()

    # ============================================================
    # AUTHENTICATION
    # ============================================================

    def validate_login(self, username, password):
        """
        Validate user credentials.
        Returns (True, user_info_dict) on success, (False, error_msg) on failure.
        """
        try:
            result = self._execute(
                "SELECT user_id, username, full_name FROM users WHERE username = %s AND password = %s",
                (username, password),
                fetchone=True
            )

            if result:
                return True, result
            return False, "Invalid username or password."

        except Exception as e:
            return False, f"Login error: {str(e)}"

    # ============================================================
    # EXPENSE CRUD OPERATIONS
    # ============================================================

    def add_expense(self, date, category, amount, payment_mode, description=""):
        """
        Insert a new expense record.
        Returns (True, expense_id) on success, (False, error_msg) on failure.
        """
        try:
            # Validate required fields
            if not date or not category or not amount or not payment_mode:
                return False, "All required fields must be filled."

            if float(amount) <= 0:
                return False, "Amount must be greater than zero."

            self._execute(
                """INSERT INTO expenses (expense_date, category, amount, payment_mode, description)
                   VALUES (%s, %s, %s, %s, %s)""",
                (date, category, float(amount), payment_mode, description),
                commit=True
            )

            new_id = self.cursor.lastrowid
            return True, new_id

        except Exception as e:
            return False, f"Failed to add expense: {str(e)}"

    def get_all_expenses(self):
        """
        Fetch all expense records, ordered by date descending (newest first).
        Returns (True, list_of_dicts) or (False, error_msg).
        """
        try:
            results = self._execute(
                """SELECT expense_id, expense_date, category, amount,
                          payment_mode, description, created_at
                   FROM expenses
                   ORDER BY expense_date DESC, expense_id DESC""",
                fetch=True
            )
            return True, results or []

        except Exception as e:
            return False, f"Failed to fetch expenses: {str(e)}"

    def get_expense_by_id(self, expense_id):
        """
        Fetch a single expense by its ID.
        Returns (True, expense_dict) or (False, error_msg).
        """
        try:
            result = self._execute(
                """SELECT expense_id, expense_date, category, amount,
                          payment_mode, description
                   FROM expenses WHERE expense_id = %s""",
                (expense_id,),
                fetchone=True
            )

            if result:
                return True, result
            return False, "Expense not found."

        except Exception as e:
            return False, f"Failed to fetch expense: {str(e)}"

    def update_expense(self, expense_id, date, category, amount, payment_mode, description=""):
        """
        Update an existing expense record.
        Returns (True, message) or (False, error_msg).
        """
        try:
            if not date or not category or not amount or not payment_mode:
                return False, "All required fields must be filled."

            if float(amount) <= 0:
                return False, "Amount must be greater than zero."

            self._execute(
                """UPDATE expenses
                   SET expense_date = %s, category = %s, amount = %s,
                       payment_mode = %s, description = %s
                   WHERE expense_id = %s""",
                (date, category, float(amount), payment_mode, description, expense_id),
                commit=True
            )

            if self.cursor.rowcount > 0:
                return True, "Expense updated successfully."
            return False, "Expense not found or no changes made."

        except Exception as e:
            return False, f"Failed to update expense: {str(e)}"

    def delete_expense(self, expense_id):
        """
        Delete an expense record by ID.
        Returns (True, message) or (False, error_msg).
        """
        try:
            self._execute(
                "DELETE FROM expenses WHERE expense_id = %s",
                (expense_id,),
                commit=True
            )

            if self.cursor.rowcount > 0:
                return True, "Expense deleted successfully."
            return False, "Expense not found."

        except Exception as e:
            return False, f"Failed to delete expense: {str(e)}"

    # ============================================================
    # SEARCH OPERATIONS
    # ============================================================

    def search_expenses(self, search_by, search_value):
        """
        Search expenses by date, category, or expense_id.
        Returns (True, list_of_dicts) or (False, error_msg).
        """
        try:
            if search_by == "expense_id":
                try:
                    exp_id = int(search_value)
                except (ValueError, TypeError):
                    return False, "Expense ID must be a valid number."
                query = "SELECT * FROM expenses WHERE expense_id = %s ORDER BY expense_date DESC"
                params = (exp_id,)

            elif search_by == "date":
                query = "SELECT * FROM expenses WHERE expense_date = %s ORDER BY expense_id DESC"
                params = (search_value,)

            elif search_by == "category":
                query = "SELECT * FROM expenses WHERE category = %s ORDER BY expense_date DESC"
                params = (search_value,)

            else:
                return False, "Invalid search criteria."

            results = self._execute(query, params, fetch=True)
            return True, results or []

        except Exception as e:
            return False, f"Search failed: {str(e)}"

    # ============================================================
    # DASHBOARD SUMMARY
    # ============================================================

    def get_dashboard_summary(self):
        """
        Get summary statistics for the dashboard.
        Returns (True, summary_dict) or (False, error_msg).
        """
        try:
            today = get_current_date()
            current_month = get_current_month()

            # Total expenses
            total_result = self._execute(
                "SELECT COALESCE(SUM(amount), 0) as total FROM expenses",
                fetchone=True
            )
            total_expense = float(total_result["total"]) if total_result else 0.0

            # Today's expenses
            today_result = self._execute(
                "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE expense_date = %s",
                (today,),
                fetchone=True
            )
            today_expense = float(today_result["total"]) if today_result else 0.0

            # Monthly expenses
            monthly_result = self._execute(
                "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE DATE_FORMAT(expense_date, '%%Y-%%m') = %s",
                (current_month,),
                fetchone=True
            )
            monthly_expense = float(monthly_result["total"]) if monthly_result else 0.0

            # Total transactions
            count_result = self._execute(
                "SELECT COUNT(*) as count FROM expenses",
                fetchone=True
            )
            total_transactions = count_result["count"] if count_result else 0

            summary = {
                "total_expense": total_expense,
                "today_expense": today_expense,
                "monthly_expense": monthly_expense,
                "total_transactions": total_transactions,
            }

            return True, summary

        except Exception as e:
            return False, f"Failed to get summary: {str(e)}"

    # ============================================================
    # MONTHLY REPORT
    # ============================================================

    def get_monthly_report(self, year_month):
        """
        Get monthly report data for a given year-month (YYYY-MM).
        Returns (True, report_dict) or (False, error_msg).
        """
        try:
            # Total expenses for the month
            total_result = self._execute(
                """SELECT COALESCE(SUM(amount), 0) as total, COUNT(*) as count
                   FROM expenses WHERE DATE_FORMAT(expense_date, '%%Y-%%m') = %s""",
                (year_month,),
                fetchone=True
            )
            total_amount = float(total_result["total"]) if total_result else 0.0
            total_count = total_result["count"] if total_result else 0

            # Category-wise breakdown
            category_result = self._execute(
                """SELECT category, SUM(amount) as total, COUNT(*) as count
                   FROM expenses WHERE DATE_FORMAT(expense_date, '%%Y-%%m') = %s
                   GROUP BY category ORDER BY total DESC""",
                (year_month,),
                fetch=True
            )
            category_wise = category_result or []

            # Highest single expense
            highest_result = self._execute(
                """SELECT expense_id, expense_date, category, amount, payment_mode, description
                   FROM expenses WHERE DATE_FORMAT(expense_date, '%%Y-%%m') = %s
                   ORDER BY amount DESC LIMIT 1""",
                (year_month,),
                fetchone=True
            )
            highest_expense = highest_result

            # Lowest single expense
            lowest_result = self._execute(
                """SELECT expense_id, expense_date, category, amount, payment_mode, description
                   FROM expenses WHERE DATE_FORMAT(expense_date, '%%Y-%%m') = %s
                   ORDER BY amount ASC LIMIT 1""",
                (year_month,),
                fetchone=True
            )
            lowest_expense = lowest_result

            # Daily breakdown
            daily_result = self._execute(
                """SELECT expense_date, SUM(amount) as total
                   FROM expenses WHERE DATE_FORMAT(expense_date, '%%Y-%%m') = %s
                   GROUP BY expense_date ORDER BY expense_date""",
                (year_month,),
                fetch=True
            )
            daily_breakdown = daily_result or []

            report = {
                "year_month": year_month,
                "total_amount": total_amount,
                "total_count": total_count,
                "category_wise": category_wise,
                "highest_expense": highest_expense,
                "lowest_expense": lowest_expense,
                "daily_breakdown": daily_breakdown,
            }

            return True, report

        except Exception as e:
            return False, f"Failed to generate report: {str(e)}"

    # ============================================================
    # CATEGORY MANAGEMENT
    # ============================================================

    def get_categories(self):
        """Get all active categories. Returns (True, list) or (False, error_msg)."""
        try:
            results = self._execute(
                "SELECT category_name FROM categories WHERE is_active = 1 ORDER BY category_name",
                fetch=True
            )
            categories = [row["category_name"] for row in (results or [])]
            return True, categories
        except Exception as e:
            return False, f"Failed to fetch categories: {str(e)}"

    def add_category(self, category_name):
        """Add a new category. Returns (True, msg) or (False, error_msg)."""
        try:
            if not category_name or not category_name.strip():
                return False, "Category name cannot be empty."

            category_name = category_name.strip()

            # Check if category already exists
            existing = self._execute(
                "SELECT category_id FROM categories WHERE category_name = %s",
                (category_name,),
                fetchone=True
            )
            if existing:
                return False, "Category already exists."

            self._execute(
                "INSERT INTO categories (category_name) VALUES (%s)",
                (category_name,),
                commit=True
            )
            return True, f"Category '{category_name}' added successfully."

        except Exception as e:
            return False, f"Failed to add category: {str(e)}"

    def delete_category(self, category_name):
        """Deactivate a category. Returns (True, msg) or (False, error_msg)."""
        try:
            self._execute(
                "UPDATE categories SET is_active = 0 WHERE category_name = %s",
                (category_name,),
                commit=True
            )
            return True, f"Category '{category_name}' deleted."

        except Exception as e:
            return False, f"Failed to delete category: {str(e)}"

    # ============================================================
    # PAYMENT MODE MANAGEMENT
    # ============================================================

    def get_payment_modes(self):
        """Get all active payment modes. Returns (True, list) or (False, error_msg)."""
        try:
            results = self._execute(
                "SELECT mode_name FROM payment_modes WHERE is_active = 1 ORDER BY mode_name",
                fetch=True
            )
            modes = [row["mode_name"] for row in (results or [])]
            return True, modes
        except Exception as e:
            return False, f"Failed to fetch payment modes: {str(e)}"

    def add_payment_mode(self, mode_name):
        """Add a new payment mode. Returns (True, msg) or (False, error_msg)."""
        try:
            if not mode_name or not mode_name.strip():
                return False, "Payment mode name cannot be empty."

            mode_name = mode_name.strip()

            existing = self._execute(
                "SELECT mode_id FROM payment_modes WHERE mode_name = %s",
                (mode_name,),
                fetchone=True
            )
            if existing:
                return False, "Payment mode already exists."

            self._execute(
                "INSERT INTO payment_modes (mode_name) VALUES (%s)",
                (mode_name,),
                commit=True
            )
            return True, f"Payment mode '{mode_name}' added successfully."

        except Exception as e:
            return False, f"Failed to add payment mode: {str(e)}"

    def delete_payment_mode(self, mode_name):
        """Deactivate a payment mode. Returns (True, msg) or (False, error_msg)."""
        try:
            self._execute(
                "UPDATE payment_modes SET is_active = 0 WHERE mode_name = %s",
                (mode_name,),
                commit=True
            )
            return True, f"Payment mode '{mode_name}' deleted."

        except Exception as e:
            return False, f"Failed to delete payment mode: {str(e)}"
