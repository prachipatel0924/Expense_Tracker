-- ============================================================
-- expense_tracker.sql
-- Database Setup Script for Expense Tracker Application
-- ============================================================
-- Run this script in MySQL Workbench or command line to set up
-- the database manually. The application can also auto-create
-- the database and tables on first run.
-- ============================================================

-- Drop database if exists (USE WITH CAUTION)
-- DROP DATABASE IF EXISTS expense_tracker_db;

-- Create database
CREATE DATABASE IF NOT EXISTS expense_tracker_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE expense_tracker_db;

-- ============================================================
-- TABLE: users
-- Stores admin user credentials for login
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL DEFAULT 'Administrator',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: categories
-- Stores expense categories (Food, Shopping, etc.)
-- ============================================================
CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: payment_modes
-- Stores payment methods (Cash, UPI, etc.)
-- ============================================================
CREATE TABLE IF NOT EXISTS payment_modes (
    mode_id INT AUTO_INCREMENT PRIMARY KEY,
    mode_name VARCHAR(50) NOT NULL UNIQUE,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ============================================================
-- TABLE: expenses
-- Stores all expense records
-- ============================================================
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
) ENGINE=InnoDB;

-- ============================================================
-- DEFAULT DATA: Admin User
-- ============================================================
INSERT IGNORE INTO users (username, password, full_name)
VALUES ('admin', 'admin123', 'Administrator');

-- ============================================================
-- DEFAULT DATA: Categories
-- ============================================================
INSERT IGNORE INTO categories (category_name) VALUES
    ('Food'),
    ('Shopping'),
    ('Petrol'),
    ('Travel'),
    ('Electricity'),
    ('Internet'),
    ('Rent'),
    ('Medical'),
    ('Entertainment'),
    ('Other');

-- ============================================================
-- DEFAULT DATA: Payment Modes
-- ============================================================
INSERT IGNORE INTO payment_modes (mode_name) VALUES
    ('Cash'),
    ('UPI'),
    ('Debit Card'),
    ('Credit Card'),
    ('Net Banking');

-- ============================================================
-- SAMPLE EXPENSE DATA (Optional - for testing)
-- Uncomment the lines below to insert sample data
-- ============================================================
/*
INSERT INTO expenses (expense_date, category, amount, payment_mode, description) VALUES
    ('2026-07-01', 'Food', 450.00, 'UPI', 'Lunch at restaurant'),
    ('2026-07-02', 'Petrol', 1000.00, 'Cash', 'Bike full tank'),
    ('2026-07-03', 'Electricity', 1500.00, 'Net Banking', 'Monthly electricity bill'),
    ('2026-07-05', 'Shopping', 2500.00, 'Credit Card', 'Clothes shopping'),
    ('2026-07-07', 'Internet', 999.00, 'UPI', 'Broadband bill'),
    ('2026-07-10', 'Food', 320.00, 'Debit Card', 'Groceries'),
    ('2026-07-12', 'Travel', 3500.00, 'Credit Card', 'Weekend trip'),
    ('2026-07-15', 'Medical', 800.00, 'Cash', 'Doctor consultation'),
    ('2026-07-18', 'Entertainment', 600.00, 'UPI', 'Movie tickets'),
    ('2026-07-20', 'Rent', 12000.00, 'Net Banking', 'Monthly house rent'),
    ('2026-07-22', 'Food', 180.00, 'Cash', 'Tea and snacks'),
    ('2026-07-25', 'Shopping', 4500.00, 'Debit Card', 'Electronics purchase'),
    ('2026-07-27', 'Petrol', 800.00, 'UPI', 'Petrol refill');
*/

-- ============================================================
-- VERIFY SETUP
-- ============================================================
-- Run these queries to verify everything is set up correctly:
-- SELECT * FROM users;
-- SELECT * FROM categories;
-- SELECT * FROM payment_modes;
-- SELECT * FROM expenses;
-- SELECT COUNT(*) as total_expenses FROM expenses;
