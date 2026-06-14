"""
STORAGE LAYER - Database functions for TJC Finance MIS
======================================================
This module handles ALL database operations (SQLite).
COMPLETELY SEPARATE from calculation logic.

Future Migration: To move to Microsoft SharePoint/Lists,
ONLY this file needs to change. Logic layer stays untouched.

Database: mis_database.db (SQLite, single-user local file)
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'mis_database.db')

def init_database():
    """Create database and tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # TABLE 1: GL-MIS Mapping (extracted from TB-UK)
    c.execute('''
    CREATE TABLE IF NOT EXISTS gl_mis_mapping (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        gl_code TEXT UNIQUE NOT NULL,
        gl_name TEXT,
        mis_head TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # TABLE 2: Raw Trial Balance (period-tagged)
    c.execute('''
    CREATE TABLE IF NOT EXISTS trial_balance_raw (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        period TEXT NOT NULL,
        gl_code TEXT NOT NULL,
        gl_name TEXT,
        opening_balance REAL DEFAULT 0,
        debit REAL DEFAULT 0,
        credit REAL DEFAULT 0,
        closing_balance REAL DEFAULT 0,
        imported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(period, gl_code)
    )
    ''')

    # TABLE 3: Adjustments/Provisions (GL-wise)
    c.execute('''
    CREATE TABLE IF NOT EXISTS adjustments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        period TEXT NOT NULL,
        gl_code TEXT NOT NULL,
        amount REAL NOT NULL,
        remark TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        created_by TEXT,
        UNIQUE(period, gl_code)
    )
    ''')

    # TABLE 4: Final Closing Balance (calculated, raw + adjustment per GL)
    c.execute('''
    CREATE TABLE IF NOT EXISTS final_closing (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        period TEXT NOT NULL,
        gl_code TEXT NOT NULL,
        raw_closing REAL DEFAULT 0,
        adjustment REAL DEFAULT 0,
        final_closing REAL DEFAULT 0,
        calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(period, gl_code)
    )
    ''')

    # TABLE 5: MIS Report (GL → MIS head aggregation)
    c.execute('''
    CREATE TABLE IF NOT EXISTS mis_report (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        period TEXT NOT NULL,
        mis_head TEXT NOT NULL,
        total_amount REAL DEFAULT 0,
        calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(period, mis_head)
    )
    ''')

    # TABLE 6: Expense Details (line-item import from D365)
    c.execute('''
    CREATE TABLE IF NOT EXISTS expense_details (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        journal_number TEXT,
        voucher TEXT,
        date TEXT,
        gl_code TEXT,
        account_name TEXT,
        amount REAL,
        vendor_name TEXT,
        description TEXT,
        imported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # TABLE 7: Expense Pivot (Account+Vendor × Month, Actual vs Provision)
    c.execute('''
    CREATE TABLE IF NOT EXISTS expense_pivot (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        period TEXT NOT NULL,
        account_name TEXT NOT NULL,
        vendor_name TEXT NOT NULL,
        actual_amount REAL DEFAULT 0,
        provision_amount REAL DEFAULT 0,
        variance REAL DEFAULT 0,
        calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(period, account_name, vendor_name)
    )
    ''')

    conn.commit()
    conn.close()

# ============= STORAGE FUNCTIONS =============
# These are the ONLY database operations.
# Calculation logic calls these functions.

def insert_gl_mis_mapping(gl_code, gl_name, mis_head):
    """Store GL → MIS mapping."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
        INSERT OR REPLACE INTO gl_mis_mapping (gl_code, gl_name, mis_head)
        VALUES (?, ?, ?)
        ''', (gl_code, gl_name, mis_head))
        conn.commit()
    except Exception as e:
        print(f"Error inserting GL mapping: {e}")
    finally:
        conn.close()

def insert_trial_balance(period, gl_code, gl_name, opening, debit, credit, closing):
    """Store raw trial balance for a period."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
        INSERT OR REPLACE INTO trial_balance_raw
        (period, gl_code, gl_name, opening_balance, debit, credit, closing_balance)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (period, gl_code, gl_name, opening, debit, credit, closing))
        conn.commit()
    except Exception as e:
        print(f"Error inserting trial balance: {e}")
    finally:
        conn.close()

def insert_adjustment(period, gl_code, amount, remark, created_by=None):
    """Store adjustment/provision entry."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
        INSERT OR REPLACE INTO adjustments (period, gl_code, amount, remark, created_by)
        VALUES (?, ?, ?, ?, ?)
        ''', (period, gl_code, amount, remark, created_by))
        conn.commit()
    except Exception as e:
        print(f"Error inserting adjustment: {e}")
    finally:
        conn.close()

def get_trial_balance(period, gl_code=None):
    """Retrieve raw trial balance data."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if gl_code:
        c.execute('SELECT * FROM trial_balance_raw WHERE period = ? AND gl_code = ?',
                  (period, gl_code))
    else:
        c.execute('SELECT * FROM trial_balance_raw WHERE period = ?', (period,))
    data = c.fetchall()
    conn.close()
    return data

def get_adjustments(period, gl_code=None):
    """Retrieve adjustments for a period."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if gl_code:
        c.execute('SELECT * FROM adjustments WHERE period = ? AND gl_code = ?',
                  (period, gl_code))
    else:
        c.execute('SELECT * FROM adjustments WHERE period = ?', (period,))
    data = c.fetchall()
    conn.close()
    return data

def get_gl_mis_mapping(gl_code=None):
    """Retrieve GL → MIS mapping."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if gl_code:
        c.execute('SELECT * FROM gl_mis_mapping WHERE gl_code = ?', (gl_code,))
    else:
        c.execute('SELECT * FROM gl_mis_mapping')
    data = c.fetchall()
    conn.close()
    return data

def insert_final_closing(period, gl_code, raw_closing, adjustment, final_closing):
    """Store calculated final closing balance."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
        INSERT OR REPLACE INTO final_closing
        (period, gl_code, raw_closing, adjustment, final_closing)
        VALUES (?, ?, ?, ?, ?)
        ''', (period, gl_code, raw_closing, adjustment, final_closing))
        conn.commit()
    except Exception as e:
        print(f"Error inserting final closing: {e}")
    finally:
        conn.close()

def get_final_closing(period, gl_code=None):
    """Retrieve calculated final closing balance."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if gl_code:
        c.execute('SELECT * FROM final_closing WHERE period = ? AND gl_code = ?',
                  (period, gl_code))
    else:
        c.execute('SELECT * FROM final_closing WHERE period = ?', (period,))
    data = c.fetchall()
    conn.close()
    return data

def insert_mis_report(period, mis_head, total_amount):
    """Store calculated MIS report line."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
        INSERT OR REPLACE INTO mis_report (period, mis_head, total_amount)
        VALUES (?, ?, ?)
        ''', (period, mis_head, total_amount))
        conn.commit()
    except Exception as e:
        print(f"Error inserting MIS report: {e}")
    finally:
        conn.close()

def get_mis_report(period):
    """Retrieve MIS report for a period."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM mis_report WHERE period = ?', (period,))
    data = c.fetchall()
    conn.close()
    return data

def insert_expense_detail(journal_number, voucher, date, gl_code, account_name,
                          amount, vendor_name, description):
    """Store expense line item."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
        INSERT INTO expense_details
        (journal_number, voucher, date, gl_code, account_name, amount, vendor_name, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (journal_number, voucher, date, gl_code, account_name, amount, vendor_name, description))
        conn.commit()
    except Exception as e:
        print(f"Error inserting expense detail: {e}")
    finally:
        conn.close()

def get_expense_details(account_name=None, vendor_name=None):
    """Retrieve expense details (optionally filtered)."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    query = 'SELECT * FROM expense_details WHERE 1=1'
    params = []
    if account_name:
        query += ' AND account_name = ?'
        params.append(account_name)
    if vendor_name:
        query += ' AND vendor_name = ?'
        params.append(vendor_name)
    c.execute(query, params)
    data = c.fetchall()
    conn.close()
    return data

def insert_expense_pivot(period, account_name, vendor_name, actual_amount, provision_amount, variance):
    """Store expense pivot row (Account+Vendor × Month)."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('''
        INSERT OR REPLACE INTO expense_pivot
        (period, account_name, vendor_name, actual_amount, provision_amount, variance)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (period, account_name, vendor_name, actual_amount, provision_amount, variance))
        conn.commit()
    except Exception as e:
        print(f"Error inserting expense pivot: {e}")
    finally:
        conn.close()

def get_expense_pivot(period):
    """Retrieve expense pivot for a period."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM expense_pivot WHERE period = ?', (period,))
    data = c.fetchall()
    conn.close()
    return data

def clear_period_data(period):
    """Clear all calculated data for a period (final_closing, mis_report, expense_pivot)."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('DELETE FROM final_closing WHERE period = ?', (period,))
        c.execute('DELETE FROM mis_report WHERE period = ?', (period,))
        c.execute('DELETE FROM expense_pivot WHERE period = ?', (period,))
        conn.commit()
    except Exception as e:
        print(f"Error clearing period data: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    init_database()
    print(f"Database initialized at: {DB_PATH}")
