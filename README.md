# Expense Tracker

A professional desktop expense management application built with Python, Tkinter, and MySQL. Designed with clean OOP architecture, modular code structure, and a modern UI suitable for academic projects and professional portfolios.

---

## Features

- **Secure Login System** - Admin authentication with session management
- **Interactive Dashboard** - Summary cards showing Total, Today's, and Monthly expenses with recent transactions
- **Add Expense** - Form with Date, Category, Amount, Payment Mode, and Description fields
- **View Expenses** - Sortable Treeview with scrollbar, selection, and pagination
- **Search Expense** - Search by Date, Category, or Expense ID
- **Update Expense** - Edit existing expense records with pre-populated form
- **Delete Expense** - Confirmation-based deletion with safety prompts
- **Monthly Report** - Category-wise breakdown, highest/lowest expense analysis, daily summary
- **Category Management** - Add and manage expense categories (Food, Shopping, Petrol, etc.)
- **Payment Mode Management** - Add and manage payment modes (Cash, UPI, Cards, Net Banking)
- **Data Validation** - Input validation for empty fields, invalid amounts, date formats
- **Exception Handling** - Comprehensive error handling with user-friendly messages
- **Auto Database Setup** - Creates database and tables on first run

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.13+ | Core programming language |
| Tkinter / ttk | GUI framework with modern widgets |
| MySQL | Relational database |
| mysql-connector-python | MySQL database connector |
| OOP Architecture | Clean, modular, maintainable code |

---

## Installation

### Prerequisites

1. **Python 3.7+** - [Download Python](https://www.python.org/downloads/)
2. **MySQL Server** - [Download MySQL](https://dev.mysql.com/downloads/mysql/)
3. **VS Code** (recommended) - [Download VS Code](https://code.visualstudio.com/)

### Step 1: Clone or Download

```bash
# Clone the repository
git clone https://github.com/prachipatel0924/Expense_Tracker.git

# Or download and extract the ZIP file
```

### Step 2: Install Python Dependencies

```bash
cd ExpenseTracker
pip install -r requirements.txt
```

### Step 3: Configure Database

Edit `config.py` to match your MySQL configuration:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",          # Your MySQL username
    "password": "",           # Your MySQL password
    "database": "expense_tracker_db",
}
```

### Step 4: Run the Application

```bash
python main.py
```

> The database, tables, and default data are created automatically on first run.

---

## Manual Database Setup (Optional)

If you prefer to set up the database manually:

1. Open MySQL Workbench or MySQL CLI
2. Run the SQL script:

```bash
mysql -u root -p < expense_tracker.sql
```

Or copy-paste the contents of `expense_tracker.sql` into MySQL Workbench and execute.

---

## Default Login Credentials

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `admin123` |

> Change the default password in production environments.

---

## Folder Structure

```
ExpenseTracker/
├── main.py                  # Application entry point
├── config.py                # Configuration constants and settings
├── database.py              # Database connection and CRUD operations
├── login.py                 # Login window and authentication
├── dashboard.py             # Main dashboard with navigation
├── expense.py               # Add/View/Search/Update/Delete expenses
├── reports.py               # Monthly report generation
├── utils.py                 # Utility functions and validation helpers
├── requirements.txt         # Python package dependencies
├── expense_tracker.sql      # Database setup SQL script
├── README.md                # Project documentation
└── assets/                  # Application assets (icons, etc.)
    └── images/              # Image files
```

---

## Database Schema

### Tables

| Table | Description |
|---|---|
| `users` | Admin user credentials |
| `categories` | Expense categories (Food, Shopping, etc.) |
| `payment_modes` | Payment methods (Cash, UPI, etc.) |
| `expenses` | All expense records |

### Entity Relationship

```
users (1) ──── (Many) expenses
categories (1) ──── (Many) expenses  [by category name]
payment_modes (1) ──── (Many) expenses [by mode name]
```

---

## Screenshots

> Add screenshots of the application here after running it.

```
Screenshots/
├── login.png           # Login screen
├── dashboard.png       # Dashboard with summary cards
├── add_expense.png     # Add expense form
├── view_expenses.png   # View all expenses table
├── search.png          # Search functionality
├── report.png          # Monthly report
├── categories.png      # Category management
└── payment_modes.png   # Payment mode management
```

---

## Architecture

The application follows **Object-Oriented Programming (OOP)** principles with separation of concerns:

- **config.py** - Single source of truth for all settings, colors, fonts, and constants
- **database.py** - `DatabaseManager` class handling all MySQL operations with parameterized queries
- **login.py** - `LoginWindow` class with UI and authentication logic
- **dashboard.py** - `Dashboard` class as the main application shell with sidebar navigation
- **expense.py** - Multiple frame classes for each expense operation (Add, View, Search, Update, Delete, Category, Payment Mode)
- **reports.py** - `MonthlyReportFrame` class for analytics and reporting
- **utils.py** - Stateless utility functions for validation, formatting, and UI helpers

---

## Project Description (For Resume)

> **Expense Tracker** - A full-featured desktop expense management application built using Python (Tkinter) and MySQL. Implemented clean OOP architecture with modular design across 8 Python modules. Features include secure admin login, CRUD operations for expenses, real-time dashboard with summary analytics, category-wise monthly reports, search functionality, and comprehensive data validation. Database layer uses parameterized queries for SQL injection prevention with auto-setup capability. Applied design patterns including MVC separation, factory methods, and observer-based frame switching.

---

## Common Errors and Fixes

| Error | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'mysql'` | mysql-connector not installed | Run `pip install mysql-connector-python` |
| `Can't connect to MySQL server` | MySQL server not running | Start MySQL service from Services or XAMPP |
| `Access denied for user 'root'` | Wrong MySQL credentials | Check `config.py` DB_CONFIG credentials |
| `Database 'expense_tracker_db' doesn't exist` | DB not created | Run `expense_tracker.sql` or let app auto-create |
| `Invalid date format` | Wrong date input | Use YYYY-MM-DD format (e.g., 2026-07-15) |
| `Amount must be greater than zero` | Zero or negative amount | Enter a positive number |
| Application doesn't open | Missing Python or wrong version | Ensure Python 3.7+ is installed and in PATH |

---

## Interview Questions & Answers

### Q1: What is the architecture of your Expense Tracker project?
**A:** The application follows Object-Oriented Programming (OOP) architecture with separation of concerns. It uses 8 modular Python files - each responsible for a specific domain: configuration, database, login, dashboard, expense CRUD, reports, and utilities. The database layer uses a `DatabaseManager` class with parameterized queries for security.

### Q2: How do you handle database connections?
**A:** I use the `mysql-connector-python` library. The `DatabaseManager` class manages the connection lifecycle with auto-reconnect capability. All queries use parameterized statements (`%s` placeholders) to prevent SQL injection attacks. Foreign key checks are enabled and transactions use explicit commit/rollback.

### Q3: How is exception handling implemented?
**A:** Every database operation and user input validation is wrapped in try-except blocks. Database errors, connection failures, invalid inputs, and unexpected exceptions are all caught with specific error messages shown to users via message boxes. The application gracefully handles failures without crashing.

### Q4: What validation have you implemented?
**A:** I validate empty fields, negative/zero amounts, amount format (digits with optional 2 decimal places), maximum amount limits, date format (YYYY-MM-DD), future dates, and database connection errors. All validation is centralized in `utils.py` for reusability.

### Q5: How does the frame switching mechanism work in the dashboard?
**A:** The `Dashboard` class maintains a `current_frame` reference. When a navigation button is clicked, the current frame is destroyed and a new frame is instantiated in the content area. Each module (expense, reports) provides frame classes that are lazily imported to avoid circular dependencies.

### Q6: What design patterns did you use?
**A:** I used the **Singleton pattern** for database connection management, the **MVC pattern** for separating UI (Tkinter frames) from business logic (DatabaseManager) and configuration (config.py), and the **Lazy Loading pattern** for frame imports in the dashboard.

### Q7: How would you scale this application?
**A:** I would migrate from Tkinter to a web-based framework (Django/Flask), replace MySQL with PostgreSQL, add user role management, implement data encryption for passwords (bcrypt), add export-to-PDF/Excel functionality, and deploy as a web application with REST API endpoints.

### Q8: What is the role of `config.py`?
**A:** `config.py` is the single source of truth for all application settings - database credentials, color palette, font definitions, default categories, payment modes, window dimensions, and date formats. This makes the application easily configurable without modifying business logic.

---

## License

This project is for educational and portfolio purposes.

---

## Author

**Prachi Patel** - MCA Final Year Project
- GitHub: [prachipatel0924](https://github.com/prachipatel0924)
- Email: prachipatel0924@gmail.com
