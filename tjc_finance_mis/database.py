"""
TJC Finance MIS - Database Layer
Database schema and operations for storing trial balance and provisions
"""

import sqlite3
import pandas as pd
from datetime import datetime
import os

DB_FILE = "tjc_finance_mis.db"

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database schema"""
    conn = get_connection()
    cursor = conn.cursor()

    # Table 1: Periods (months)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS periods (
            period_id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_name TEXT UNIQUE NOT NULL,
            period_date DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Table 2: GL-MIS Mapping
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gl_mis_mapping (
            mapping_id INTEGER PRIMARY KEY AUTOINCREMENT,
            gl_code TEXT NOT NULL,
            gl_name TEXT,
            mis_head TEXT NOT NULL,
            mis_category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(gl_code)
        )
    ''')

    # Table 3: Trial Balance Raw (imported from D365)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trial_balance_raw (
            tb_id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_id INTEGER,
            gl_code TEXT,
            gl_name TEXT,
            opening_balance REAL,
            debit REAL,
            credit REAL,
            closing_balance REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(period_id) REFERENCES periods(period_id)
        )
    ''')

    # Table 4: GL Provisions (manual adjustments)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gl_provisions (
            prov_id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_id INTEGER,
            gl_code TEXT,
            provision_amount REAL NOT NULL,
            provision_type TEXT,
            description TEXT,
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(period_id) REFERENCES periods(period_id)
        )
    ''')

    # Table 5: Final Trial Balance (with provisions)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trial_balance_final (
            final_tb_id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_id INTEGER,
            gl_code TEXT,
            gl_name TEXT,
            mis_head TEXT,
            raw_closing_balance REAL,
            provision_amount REAL DEFAULT 0,
            final_closing_balance REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(period_id) REFERENCES periods(period_id)
        )
    ''')

    # Table 6: Expense Schedule (detailed vendor data)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expense_schedule (
            exp_id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_id INTEGER,
            gl_code TEXT,
            account_name TEXT,
            vendor_name TEXT,
            expense_amount REAL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(period_id) REFERENCES periods(period_id)
        )
    ''')

    # Table 7: Expense Provisions (vendor-wise adjustments)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expense_provisions (
            exp_prov_id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_id INTEGER,
            gl_code TEXT,
            account_name TEXT,
            vendor_name TEXT,
            provision_amount REAL,
            provision_reason TEXT,
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(period_id) REFERENCES periods(period_id)
        )
    ''')

    # Table 8: Users (for multi-user tracking)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT,
            role TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()
    return True

def add_period(period_name, period_date):
    """Add a new period (month)"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO periods (period_name, period_date)
            VALUES (?, ?)
        ''', (period_name, period_date))
        conn.commit()
        period_id = cursor.lastrowid
        conn.close()
        return period_id
    except sqlite3.IntegrityError:
        return None

def get_periods():
    """Get all periods"""
    conn = get_connection()
    df = pd.read_sql_query('SELECT * FROM periods ORDER BY period_date DESC', conn)
    conn.close()
    return df

def add_gl_mis_mapping(gl_code, gl_name, mis_head, mis_category=""):
    """Add GL to MIS head mapping"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO gl_mis_mapping (gl_code, gl_name, mis_head, mis_category)
            VALUES (?, ?, ?, ?)
        ''', (gl_code, gl_name, mis_head, mis_category))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False

def get_gl_mis_mapping():
    """Get all GL-MIS mappings"""
    conn = get_connection()
    df = pd.read_sql_query('SELECT * FROM gl_mis_mapping', conn)
    conn.close()
    return df

def import_trial_balance(period_id, df_tb):
    """Import trial balance from DataFrame"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        for _, row in df_tb.iterrows():
            cursor.execute('''
                INSERT INTO trial_balance_raw
                (period_id, gl_code, gl_name, opening_balance, debit, credit, closing_balance)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                period_id,
                str(row.get('GL Code', row.get('gl_code', ''))).strip(),
                str(row.get('GL Name', row.get('gl_name', ''))).strip(),
                float(row.get('Opening Balance', row.get('opening_balance', 0)) or 0),
                float(row.get('Debit', row.get('debit', 0)) or 0),
                float(row.get('Credit', row.get('credit', 0)) or 0),
                float(row.get('Closing Balance', row.get('closing_balance', 0)) or 0)
            ))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error importing TB: {e}")
        return False

def add_gl_provision(period_id, gl_code, provision_amount, provision_type, description, created_by):
    """Add a GL-level provision"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO gl_provisions (period_id, gl_code, provision_amount, provision_type, description, created_by)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (period_id, gl_code, provision_amount, provision_type, description, created_by))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding provision: {e}")
        return False

def calculate_final_trial_balance(period_id):
    """Calculate final trial balance with provisions"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Clear existing final TB for this period
        cursor.execute('DELETE FROM trial_balance_final WHERE period_id = ?', (period_id,))

        # Join TB, mappings, and provisions
        query = '''
            SELECT
                tb.gl_code,
                tb.gl_name,
                COALESCE(m.mis_head, 'Unmapped') as mis_head,
                tb.closing_balance as raw_closing,
                COALESCE(SUM(p.provision_amount), 0) as prov_amount
            FROM trial_balance_raw tb
            LEFT JOIN gl_mis_mapping m ON tb.gl_code = m.gl_code
            LEFT JOIN gl_provisions p ON tb.gl_code = p.gl_code AND p.period_id = ?
            WHERE tb.period_id = ?
            GROUP BY tb.gl_code, tb.gl_name, m.mis_head, tb.closing_balance
        '''

        cursor.execute(query, (period_id, period_id))
        results = cursor.fetchall()

        # Insert into final TB
        for row in results:
            final_closing = row[3] + row[4]  # raw_closing + provision
            cursor.execute('''
                INSERT INTO trial_balance_final
                (period_id, gl_code, gl_name, mis_head, raw_closing_balance, provision_amount, final_closing_balance)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (period_id, row[0], row[1], row[2], row[3], row[4], final_closing))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error calculating final TB: {e}")
        return False

def get_final_trial_balance(period_id):
    """Get final trial balance for a period"""
    conn = get_connection()
    df = pd.read_sql_query('''
        SELECT gl_code, gl_name, mis_head, raw_closing_balance, provision_amount, final_closing_balance
        FROM trial_balance_final
        WHERE period_id = ?
        ORDER BY mis_head, gl_code
    ''', conn, params=(period_id,))
    conn.close()
    return df

def get_mis_summary(period_id):
    """Get MIS summary (by MIS head)"""
    conn = get_connection()
    df = pd.read_sql_query('''
        SELECT
            mis_head,
            SUM(raw_closing_balance) as raw_total,
            SUM(provision_amount) as provision_total,
            SUM(final_closing_balance) as final_total
        FROM trial_balance_final
        WHERE period_id = ?
        GROUP BY mis_head
        ORDER BY mis_head
    ''', conn, params=(period_id,))
    conn.close()
    return df

def export_trial_balance_to_excel(period_id, filename=None):
    """Export final trial balance to Excel"""
    if filename is None:
        period = get_periods()
        if len(period) > 0:
            period_name = period[period['period_id'] == period_id]['period_name'].values[0]
            filename = f"Trial_Balance_{period_name}.xlsx"
        else:
            filename = "Trial_Balance.xlsx"

    df = get_final_trial_balance(period_id)
    df.to_excel(filename, index=False, sheet_name='Trial Balance')
    return filename

def import_expense_schedule(period_id, df_expenses):
    """Import expense schedule from DataFrame"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Clear existing expenses for this period
        cursor.execute('DELETE FROM expense_schedule WHERE period_id = ?', (period_id,))

        imported_count = 0
        for _, row in df_expenses.iterrows():
            # Support multiple column name variations
            gl_code = str(row.get('GL Code', row.get('gl_code', row.get('Ledger account', '')))).strip()
            account_name = str(row.get('Account Name', row.get('account_name', row.get('Account name', '')))).strip()
            vendor_name = str(row.get('Vendor Name', row.get('vendor_name', row.get('Vendor name', '')))).strip()
            amount = float(row.get('Amount', row.get('expense_amount', 0)) or 0)
            description = str(row.get('Description', row.get('description', ''))).strip()

            # Only insert if we have at least GL code and vendor name
            if gl_code and vendor_name:
                cursor.execute('''
                    INSERT INTO expense_schedule
                    (period_id, gl_code, account_name, vendor_name, expense_amount, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (period_id, gl_code, account_name, vendor_name, amount, description))
                imported_count += 1

        conn.commit()
        conn.close()
        print(f"✓ Successfully imported {imported_count} expense records for period {period_id}")
        return True
    except Exception as e:
        print(f"Error importing expenses: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_expense_pivot(period_id, gl_code=None):
    """Get expense pivot data for a period (month-wise)"""
    try:
        conn = get_connection()
        query = '''
            SELECT vendor_name, account_name, gl_code, SUM(expense_amount) as total_amount
            FROM expense_schedule
            WHERE period_id = ?
        '''
        params = [period_id]

        if gl_code:
            query += ' AND gl_code = ?'
            params.append(gl_code)

        query += ' GROUP BY vendor_name, account_name, gl_code'

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting expense pivot: {e}")
        return pd.DataFrame()

def add_expense_provision(period_id, gl_code, account_name, vendor_name, provision_amount, reason, created_by):
    """Add an expense-level provision"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO expense_provisions
            (period_id, gl_code, account_name, vendor_name, provision_amount, provision_reason, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (period_id, gl_code, account_name, vendor_name, provision_amount, reason, created_by))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding expense provision: {e}")
        return False

def get_expense_provisions(period_id):
    """Get all expense provisions for a period"""
    conn = get_connection()
    df = pd.read_sql_query('''
        SELECT gl_code, account_name, vendor_name, provision_amount, provision_reason
        FROM expense_provisions
        WHERE period_id = ?
        ORDER BY gl_code, vendor_name
    ''', conn, params=(period_id,))
    conn.close()
    return df

def get_financial_summary(period_id):
    """Get financial summary for P&L, Balance Sheet, Cash Flow"""
    try:
        conn = get_connection()

        # Get final TB with MIS heads
        query = '''
            SELECT mis_head, final_closing_balance
            FROM trial_balance_final
            WHERE period_id = ?
        '''
        df = pd.read_sql_query(query, conn, params=(period_id,))
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting financial summary: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    init_database()
    print("Database initialized successfully!")
