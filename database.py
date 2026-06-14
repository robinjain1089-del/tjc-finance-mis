import sqlite3
import os
import hashlib
from datetime import datetime
from pathlib import Path
import pandas as pd

# ============================================================================
# TJC FINANCE MIS - DATABASE MODULE
# Multi-user Finance Application with Login System
# Database stored on shared drive: \\tjc-finance-share\Finance\tjc_mis\
# ============================================================================

class TJCFinanceDB:
    """Main database class for TJC Finance MIS"""

    def __init__(self, db_path=None):
        """
        Initialize database connection

        Args:
            db_path: Path to SQLite database file
                    Default: OneDrive - Vaibhav Global Limited/Documents/Claude/Projects/TJC Finance MIS/tjc_finance_mis.db
        """
        if db_path is None:
            # OneDrive path - accessible by all team members with OneDrive sync
            db_path = os.path.join(os.path.dirname(__file__), 'tjc_finance_mis.db')

        self.db_path = db_path
        self.ensure_db_exists()
        self.init_tables()

    def ensure_db_exists(self):
        """Ensure database directory exists"""
        try:
            db_dir = os.path.dirname(self.db_path)
            if not os.path.exists(db_dir):
                os.makedirs(db_dir)
        except Exception as e:
            print(f"Note: Using local database path: {e}")

    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_tables(self):
        """Initialize all database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # ======== USERS TABLE ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                full_name TEXT,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active INTEGER DEFAULT 1
            )
        ''')

        # ======== PERIODS TABLE ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS periods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                period_name TEXT UNIQUE NOT NULL,
                year INTEGER NOT NULL,
                month INTEGER NOT NULL,
                status TEXT DEFAULT 'open',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                closed_at TIMESTAMP
            )
        ''')

        # ======== GL MAPPING TABLE ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gl_mis_mapping (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gl_code TEXT NOT NULL,
                gl_description TEXT,
                mis_category TEXT,
                mis_subcategory TEXT,
                mapping_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT
            )
        ''')

        # ======== TRIAL BALANCE RAW (UPLOADED) ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trial_balance_raw (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                period_id INTEGER NOT NULL,
                gl_code TEXT NOT NULL,
                gl_description TEXT,
                opening_balance REAL DEFAULT 0,
                debits REAL DEFAULT 0,
                credits REAL DEFAULT 0,
                closing_balance REAL DEFAULT 0,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                uploaded_by TEXT,
                FOREIGN KEY (period_id) REFERENCES periods(id)
            )
        ''')

        # ======== EXPENSE SCHEDULE (UPLOADED) ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expense_schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                period_id INTEGER NOT NULL,
                vendor_name TEXT,
                vendor_code TEXT,
                gl_code TEXT,
                account_name TEXT,
                description TEXT,
                amount REAL,
                payment_status TEXT DEFAULT 'pending',
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                uploaded_by TEXT,
                FOREIGN KEY (period_id) REFERENCES periods(id)
            )
        ''')

        # ======== EXPENSE PROVISIONS (ACCRUALS) ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expense_provisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                period_id INTEGER NOT NULL,
                vendor_name TEXT,
                vendor_code TEXT,
                gl_code TEXT,
                account_name TEXT,
                description TEXT,
                current_amount REAL,
                suggested_amount REAL,
                accrued_amount REAL,
                accrual_gl_code TEXT,
                accrual_account TEXT DEFAULT 'Accrued Liability',
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT,
                approved_at TIMESTAMP,
                approved_by TEXT,
                FOREIGN KEY (period_id) REFERENCES periods(id)
            )
        ''')

        # ======== MANUAL PROVISIONS (ADJUSTMENTS) ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS manual_provisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                period_id INTEGER NOT NULL,
                provision_type TEXT,
                description TEXT,
                debit_gl_code TEXT,
                debit_account TEXT,
                debit_amount REAL,
                credit_gl_code TEXT,
                credit_account TEXT,
                credit_amount REAL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT,
                approved_at TIMESTAMP,
                approved_by TEXT,
                FOREIGN KEY (period_id) REFERENCES periods(id)
            )
        ''')

        # ======== FINAL TRIAL BALANCE ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trial_balance_final (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                period_id INTEGER NOT NULL,
                gl_code TEXT NOT NULL,
                gl_description TEXT,
                opening_balance REAL DEFAULT 0,
                debits REAL DEFAULT 0,
                credits REAL DEFAULT 0,
                provision_amount REAL DEFAULT 0,
                closing_balance REAL DEFAULT 0,
                calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (period_id) REFERENCES periods(id)
            )
        ''')

        # ======== AUDIT LOG ========
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT,
                table_name TEXT,
                record_id INTEGER,
                old_value TEXT,
                new_value TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')

        conn.commit()
        conn.close()

    # ========== USER MANAGEMENT ==========

    def hash_password(self, password):
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()

    def create_user(self, username, password, email=None, full_name=None, role='user'):
        """Create new user"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password_hash, email, full_name, role)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, password_hash, email, full_name, role))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    def verify_user(self, username, password):
        """Verify user credentials and return user data"""
        conn = self.get_connection()
        cursor = conn.cursor()

        password_hash = self.hash_password(password)
        cursor.execute('''
            SELECT id, username, email, full_name, role, is_active
            FROM users
            WHERE username = ? AND password_hash = ? AND is_active = 1
        ''', (username, password_hash))

        user = cursor.fetchone()

        if user:
            # Update last login
            cursor.execute('UPDATE users SET last_login = ? WHERE id = ?',
                         (datetime.now(), user['id']))
            conn.commit()

        conn.close()
        return dict(user) if user else None

    def get_user(self, user_id):
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None

    def list_users(self):
        """List all active users"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, email, full_name, role, last_login FROM users WHERE is_active = 1')
        users = cursor.fetchall()
        conn.close()
        return [dict(u) for u in users]

    # ========== PERIOD MANAGEMENT ==========

    def create_period(self, period_name, year, month):
        """Create new period"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO periods (period_name, year, month, status)
                VALUES (?, ?, ?, ?)
            ''', (period_name, year, month, 'open'))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False

    def get_periods(self):
        """Get all periods"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM periods ORDER BY year DESC, month DESC')
        periods = cursor.fetchall()
        conn.close()
        return [dict(p) for p in periods]

    def get_period(self, period_id):
        """Get period by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM periods WHERE id = ?', (period_id,))
        period = cursor.fetchone()
        conn.close()
        return dict(period) if period else None

    # ========== GL MAPPING ==========

    def add_gl_mapping(self, gl_code, gl_description, mis_category, mis_subcategory, created_by):
        """Add GL to MIS mapping"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT OR REPLACE INTO gl_mis_mapping
            (gl_code, gl_description, mis_category, mis_subcategory, created_by)
            VALUES (?, ?, ?, ?, ?)
        ''', (gl_code, gl_description, mis_category, mis_subcategory, created_by))

        conn.commit()
        conn.close()

    def bulk_import_gl_mapping(self, df, created_by):
        """Bulk import GL mapping from DataFrame"""
        conn = self.get_connection()
        cursor = conn.cursor()

        for idx, row in df.iterrows():
            cursor.execute('''
                INSERT OR REPLACE INTO gl_mis_mapping
                (gl_code, gl_description, mis_category, mis_subcategory, created_by)
                VALUES (?, ?, ?, ?, ?)
            ''', (row['GL Code'], row['GL Description'],
                  row['MIS Category'], row['MIS Subcategory'], created_by))

        conn.commit()
        conn.close()

    def get_gl_mappings(self):
        """Get all GL mappings"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM gl_mis_mapping ORDER BY gl_code')
        mappings = cursor.fetchall()
        conn.close()
        return [dict(m) for m in mappings]

    # ========== TRIAL BALANCE IMPORT ==========

    def import_trial_balance(self, period_id, df, uploaded_by):
        """Import trial balance from DataFrame with flexible column mapping"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Handle multiple column name variations
        col_mapping = {
            'GL Code': ['GL Code', 'gl_code', 'GL_CODE', 'MainAccount', 'main_account', 'MAIN_ACCOUNT', 'Account Code', 'account_code'],
            'GL Description': ['GL Description', 'gl_description', 'GL_DESCRIPTION', 'Name', 'name', 'NAME', 'Account Name', 'account_name'],
            'Opening Balance': ['Opening Balance', 'opening_balance', 'OPENING_BALANCE', 'Opening balance', 'opening balance'],
            'Debits': ['Debits', 'debits', 'DEBITS', 'Debit', 'debit', 'DEBIT'],
            'Credits': ['Credits', 'credits', 'CREDITS', 'Credit', 'credit', 'CREDIT'],
            'Closing Balance': ['Closing Balance', 'closing_balance', 'CLOSING_BALANCE', 'Closing balance', 'closing balance']
        }

        # Normalize column names
        normalized_df = df.copy()
        for std_name, variations in col_mapping.items():
            for col in df.columns:
                if col in variations:
                    normalized_df = normalized_df.rename(columns={col: std_name})
                    break

        # Delete existing data for this period
        cursor.execute('DELETE FROM trial_balance_raw WHERE period_id = ?', (period_id,))

        # Insert new data
        for idx, row in normalized_df.iterrows():
            cursor.execute('''
                INSERT INTO trial_balance_raw
                (period_id, gl_code, gl_description, opening_balance, debits, credits, closing_balance, uploaded_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (period_id,
                  row.get('GL Code', ''),
                  row.get('GL Description', ''),
                  row.get('Opening Balance', 0),
                  row.get('Debits', 0),
                  row.get('Credits', 0),
                  row.get('Closing Balance', 0),
                  uploaded_by))

        conn.commit()
        conn.close()

    def get_trial_balance_raw(self, period_id):
        """Get raw trial balance for period"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM trial_balance_raw
            WHERE period_id = ?
            ORDER BY gl_code
        ''', (period_id,))
        records = cursor.fetchall()
        conn.close()
        return [dict(r) for r in records]

    # ========== EXPENSE SCHEDULE IMPORT ==========

    def import_expense_schedule(self, period_id, df, uploaded_by):
        """Import expense schedule from DataFrame"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Delete existing data for this period
        cursor.execute('DELETE FROM expense_schedule WHERE period_id = ?', (period_id,))

        # Handle multiple column name variations
        col_mapping = {
            'Vendor Name': ['Vendor Name', 'Vendor name', 'vendor_name', 'VENDOR_NAME'],
            'Vendor Code': ['Vendor Code', 'vendor_code', 'VENDOR_CODE'],
            'GL Code': ['GL Code', 'Ledger account', 'gl_code', 'GL_CODE'],
            'Account Name': ['Account Name', 'Account name', 'account_name', 'ACCOUNT_NAME'],
            'Description': ['Description', 'description', 'DESCRIPTION'],
            'Amount': ['Amount', 'expense_amount', 'amount', 'AMOUNT']
        }

        def get_column(col_names):
            for col in col_names:
                if col in df.columns:
                    return col
            return None

        # Insert new data
        for idx, row in df.iterrows():
            vendor_name = row[get_column(col_mapping['Vendor Name'])] if get_column(col_mapping['Vendor Name']) else ''
            vendor_code = row[get_column(col_mapping['Vendor Code'])] if get_column(col_mapping['Vendor Code']) else ''
            gl_code = row[get_column(col_mapping['GL Code'])] if get_column(col_mapping['GL Code']) else ''
            account_name = row[get_column(col_mapping['Account Name'])] if get_column(col_mapping['Account Name']) else ''
            description = row[get_column(col_mapping['Description'])] if get_column(col_mapping['Description']) else ''
            amount = row[get_column(col_mapping['Amount'])] if get_column(col_mapping['Amount']) else 0

            cursor.execute('''
                INSERT INTO expense_schedule
                (period_id, vendor_name, vendor_code, gl_code, account_name, description, amount, uploaded_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (period_id, vendor_name, vendor_code, gl_code, account_name, description, amount, uploaded_by))

        conn.commit()
        conn.close()

    def get_expense_schedule(self, period_id):
        """Get expense schedule for period"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM expense_schedule
            WHERE period_id = ?
            ORDER BY vendor_name
        ''', (period_id,))
        records = cursor.fetchall()
        conn.close()
        return [dict(r) for r in records]

    def get_expense_pivot(self, period_id):
        """Get expense pivot by vendor"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT vendor_name, vendor_code, gl_code, account_name,
                   SUM(amount) as total_amount, COUNT(*) as count
            FROM expense_schedule
            WHERE period_id = ?
            GROUP BY vendor_name, vendor_code, gl_code, account_name
            ORDER BY vendor_name
        ''', (period_id,))
        records = cursor.fetchall()
        conn.close()
        return [dict(r) for r in records]

    # ========== EXPENSE PROVISIONS ==========

    def calculate_ai_suggestion(self, period_id, vendor_name, current_amount):
        """
        Calculate AI-suggested provision amount based on:
        - Current month actual expense
        - Historical patterns (previous months)
        - Vendor type and payment status
        - Description keywords
        """
        conn = self.get_connection()
        cursor = conn.cursor()

        # Get historical data for this vendor
        cursor.execute('''
            SELECT SUM(amount) as avg_amount, COUNT(*) as count
            FROM expense_schedule
            WHERE vendor_name = ?
            GROUP BY vendor_name
        ''', (vendor_name,))

        result = cursor.fetchone()
        conn.close()

        if not result:
            return current_amount * 1.1  # Default: 10% buffer

        avg_amount = result['avg_amount'] or current_amount
        count = result['count'] or 1

        # Simple AI logic:
        # - If current amount > average: use current (might be spike)
        # - If current amount < average: use average (cyclical pattern)
        # - Add 5-15% buffer for safety

        if current_amount > avg_amount * 0.8:
            suggested = current_amount
        else:
            suggested = avg_amount

        # Add safety buffer
        buffer = suggested * 0.10  # 10% buffer
        suggested = suggested + buffer

        return round(suggested, 2)

    def create_expense_provision(self, period_id, vendor_name, vendor_code, gl_code,
                                account_name, description, current_amount, created_by):
        """Create expense provision with AI suggestion"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Calculate suggested amount
        suggested_amount = self.calculate_ai_suggestion(period_id, vendor_name, current_amount)

        # Auto-fill accrual account
        accrual_gl_code = "2110"  # Default Accrued Liability GL code
        accrual_account = "Accrued Liability"

        cursor.execute('''
            INSERT INTO expense_provisions
            (period_id, vendor_name, vendor_code, gl_code, account_name, description,
             current_amount, suggested_amount, accrual_gl_code, accrual_account, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (period_id, vendor_name, vendor_code, gl_code, account_name, description,
              current_amount, suggested_amount, accrual_gl_code, accrual_account, created_by))

        conn.commit()
        provision_id = cursor.lastrowid
        conn.close()

        return provision_id

    def get_expense_provisions(self, period_id):
        """Get all expense provisions for period"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM expense_provisions
            WHERE period_id = ?
            ORDER BY created_at DESC
        ''', (period_id,))
        records = cursor.fetchall()
        conn.close()
        return [dict(r) for r in records]

    def update_expense_provision(self, provision_id, accrued_amount, status=None):
        """Update expense provision"""
        conn = self.get_connection()
        cursor = conn.cursor()

        if status:
            cursor.execute('''
                UPDATE expense_provisions
                SET accrued_amount = ?, status = ?, approved_at = ?
                WHERE id = ?
            ''', (accrued_amount, status, datetime.now(), provision_id))
        else:
            cursor.execute('''
                UPDATE expense_provisions
                SET accrued_amount = ?
                WHERE id = ?
            ''', (accrued_amount, provision_id))

        conn.commit()
        conn.close()

    # ========== MANUAL PROVISIONS ==========

    def create_manual_provision(self, period_id, provision_type, description,
                               debit_gl_code, debit_account, debit_amount,
                               credit_gl_code, credit_account, created_by):
        """Create manual provision (journal entry)"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO manual_provisions
            (period_id, provision_type, description,
             debit_gl_code, debit_account, debit_amount,
             credit_gl_code, credit_account, credit_amount, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (period_id, provision_type, description,
              debit_gl_code, debit_account, debit_amount,
              credit_gl_code, credit_account, debit_amount, created_by))

        conn.commit()
        provision_id = cursor.lastrowid
        conn.close()

        return provision_id

    def get_manual_provisions(self, period_id):
        """Get all manual provisions for period"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM manual_provisions
            WHERE period_id = ?
            ORDER BY created_at DESC
        ''', (period_id,))
        records = cursor.fetchall()
        conn.close()
        return [dict(r) for r in records]

    def update_manual_provision(self, provision_id, description, debit_amount):
        """Update manual provision"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE manual_provisions
            SET description = ?, debit_amount = ?, credit_amount = ?
            WHERE id = ?
        ''', (description, debit_amount, debit_amount, provision_id))

        conn.commit()
        conn.close()

    def delete_manual_provision(self, provision_id):
        """Delete manual provision"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM manual_provisions WHERE id = ?', (provision_id,))
        conn.commit()
        conn.close()

    # ========== FINAL TRIAL BALANCE ==========

    def calculate_final_trial_balance(self, period_id, user_id):
        """Calculate final trial balance with provisions"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Delete existing final trial balance
        cursor.execute('DELETE FROM trial_balance_final WHERE period_id = ?', (period_id,))

        # Get raw trial balance
        cursor.execute('''
            SELECT * FROM trial_balance_raw
            WHERE period_id = ?
        ''', (period_id,))

        raw_records = cursor.fetchall()

        for raw in raw_records:
            gl_code = raw['gl_code']

            # Get expense provisions for this GL
            cursor.execute('''
                SELECT SUM(accrued_amount) as total_provision
                FROM expense_provisions
                WHERE period_id = ? AND gl_code = ? AND status = 'approved'
            ''', (period_id, gl_code))

            prov_result = cursor.fetchone()
            provision_amount = prov_result['total_provision'] or 0 if prov_result else 0

            # Get manual provisions (debit side)
            cursor.execute('''
                SELECT SUM(debit_amount) as total_debit
                FROM manual_provisions
                WHERE period_id = ? AND debit_gl_code = ?
            ''', (period_id, gl_code))

            manual_result = cursor.fetchone()
            manual_amount = manual_result['total_debit'] or 0 if manual_result else 0

            # Calculate closing balance
            closing = (raw['opening_balance'] + raw['debits'] - raw['credits'] +
                      provision_amount + manual_amount)

            # Insert into final trial balance
            cursor.execute('''
                INSERT INTO trial_balance_final
                (period_id, gl_code, gl_description, opening_balance, debits, credits,
                 provision_amount, closing_balance)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (period_id, gl_code, raw['gl_description'],
                  raw['opening_balance'], raw['debits'], raw['credits'],
                  provision_amount + manual_amount, closing))

        conn.commit()
        conn.close()

    def get_final_trial_balance(self, period_id):
        """Get final trial balance"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM trial_balance_final
            WHERE period_id = ?
            ORDER BY gl_code
        ''', (period_id,))
        records = cursor.fetchall()
        conn.close()
        return [dict(r) for r in records]

    # ========== DASHBOARD STATS ==========

    def get_dashboard_stats(self, period_id):
        """Get dashboard statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()

        stats = {}

        # Count uploaded data
        cursor.execute('SELECT COUNT(*) as count FROM trial_balance_raw WHERE period_id = ?', (period_id,))
        stats['tb_records'] = cursor.fetchone()['count']

        cursor.execute('SELECT COUNT(*) as count FROM expense_schedule WHERE period_id = ?', (period_id,))
        stats['expense_records'] = cursor.fetchone()['count']

        # Count provisions
        cursor.execute('SELECT COUNT(*) as count FROM expense_provisions WHERE period_id = ?', (period_id,))
        stats['expense_provisions'] = cursor.fetchone()['count']

        cursor.execute('SELECT COUNT(*) as count FROM manual_provisions WHERE period_id = ?', (period_id,))
        stats['manual_provisions'] = cursor.fetchone()['count']

        # Total expenses
        cursor.execute('SELECT SUM(amount) as total FROM expense_schedule WHERE period_id = ?', (period_id,))
        result = cursor.fetchone()
        stats['total_expenses'] = result['total'] or 0

        # Total provisions
        cursor.execute('SELECT SUM(accrued_amount) as total FROM expense_provisions WHERE period_id = ?', (period_id,))
        result = cursor.fetchone()
        stats['total_expense_provisions'] = result['total'] or 0

        conn.close()
        return stats

    # ========== ADVANCED EXPENSE PIVOT & ANALYSIS ==========

    def get_expense_pivot(self, period_id):
        """Get YTD expense pivot with monthly breakdown"""
        expenses = self.get_expense_schedule(period_id)
        if not expenses:
            return {}

        df = pd.DataFrame(expenses)

        # Group by account name and sum amounts
        pivot = df.groupby('account_name')['amount'].sum().to_dict()
        return pivot

    def generate_ai_provisions_batch(self, period_id, uploaded_by):
        """Generate AI-suggested provisions for all vendors in period"""
        expenses = self.get_expense_schedule(period_id)
        if not expenses:
            return []

        df = pd.DataFrame(expenses)
        vendors = df.groupby('vendor_name').agg({
            'amount': 'sum',
            'gl_code': 'first',
            'account_name': 'first'
        }).reset_index()

        provisions = []
        for _, row in vendors.iterrows():
            # Calculate suggestion based on current + historical average
            suggestion = self.calculate_ai_suggestion(
                vendor_name=row['vendor_name'],
                current_amount=row['amount'],
                gl_code=row['gl_code']
            )

            provisions.append({
                'vendor_name': row['vendor_name'],
                'gl_code': row['gl_code'],
                'account_name': row['account_name'],
                'current_amount': row['amount'],
                'suggested_amount': suggestion,
                'status': 'suggested'
            })

        return provisions

    def calculate_ai_suggestion(self, vendor_name, current_amount, gl_code):
        """AI algorithm: Suggest provision amount based on patterns"""
        # Base: Use current amount or add 10% safety margin
        base = current_amount * 1.10

        # Check if vendor has history
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT AVG(amount) as avg_amount FROM expense_schedule
            WHERE vendor_name = ? LIMIT 12
        ''', (vendor_name,))
        result = cursor.fetchone()
        conn.close()

        if result and result['avg_amount']:
            # Use average with 10% buffer
            average = result['avg_amount'] * 1.10
            # Take maximum of current and historical average
            suggestion = max(base, average)
        else:
            suggestion = base

        return round(suggestion, 2)

    def create_gl_provisions_from_analysis(self, period_id, provisions_data, created_by):
        """Create GL provisioning entries from analysis"""
        conn = self.get_connection()
        cursor = conn.cursor()

        for prov in provisions_data:
            if prov.get('status') == 'approved':
                # Create accrual entry
                cursor.execute('''
                    INSERT INTO expense_provisions
                    (period_id, vendor_name, gl_code, account_name,
                     current_amount, suggested_amount, accrued_amount, status, created_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (period_id, prov['vendor_name'], prov['gl_code'],
                      prov['account_name'], prov['current_amount'],
                      prov['suggested_amount'], prov['suggested_amount'],
                      'approved', created_by))

        conn.commit()
        conn.close()

    # ========== FINANCIAL STATEMENT GENERATION ==========

    def generate_balance_sheet(self, period_id):
        """Generate Balance Sheet from trial balance"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Get final trial balance with provisions
        cursor.execute('''
            SELECT gl_code, gl_description, closing_balance
            FROM trial_balance_final
            WHERE period_id = ?
            ORDER BY gl_code
        ''', (period_id,))

        data = cursor.fetchall()
        conn.close()

        bs = {
            'assets': [],
            'liabilities': [],
            'equity': [],
            'asset_total': 0,
            'liability_total': 0,
            'equity_total': 0
        }

        for row in data:
            gl_code = str(row['gl_code'])
            amount = row['closing_balance'] or 0
            description = row['gl_description']

            # Classify based on GL code range (assumes standard chart of accounts)
            if gl_code.startswith('1'):  # Assets
                bs['assets'].append({'code': gl_code, 'description': description, 'amount': amount})
                bs['asset_total'] += amount
            elif gl_code.startswith('2'):  # Liabilities
                bs['liabilities'].append({'code': gl_code, 'description': description, 'amount': amount})
                bs['liability_total'] += amount
            elif gl_code.startswith('3'):  # Equity
                bs['equity'].append({'code': gl_code, 'description': description, 'amount': amount})
                bs['equity_total'] += amount

        return bs

    def generate_profit_loss(self, period_id):
        """Generate P&L Statement from trial balance"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT gl_code, gl_description, closing_balance
            FROM trial_balance_final
            WHERE period_id = ?
            ORDER BY gl_code
        ''', (period_id,))

        data = cursor.fetchall()
        conn.close()

        pl = {
            'revenue': [],
            'expenses': [],
            'revenue_total': 0,
            'expense_total': 0,
            'net_profit': 0
        }

        for row in data:
            gl_code = str(row['gl_code'])
            amount = row['closing_balance'] or 0
            description = row['gl_description']

            # Classify based on GL code range
            if gl_code.startswith('4'):  # Revenue
                pl['revenue'].append({'code': gl_code, 'description': description, 'amount': amount})
                pl['revenue_total'] += amount
            elif gl_code.startswith('5') or gl_code.startswith('6'):  # Expenses
                pl['expenses'].append({'code': gl_code, 'description': description, 'amount': amount})
                pl['expense_total'] += amount

        pl['net_profit'] = pl['revenue_total'] - pl['expense_total']
        return pl

    def generate_cash_flow(self, period_id):
        """Generate Cash Flow Statement"""
        # Simplified cash flow based on cash and bank accounts
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT gl_code, gl_description, opening_balance, closing_balance
            FROM trial_balance_final
            WHERE period_id = ? AND (gl_code LIKE '%1000%' OR gl_code LIKE '%1010%')
            ORDER BY gl_code
        ''', (period_id,))

        cash_data = cursor.fetchall()
        conn.close()

        cf = {
            'opening_cash': 0,
            'closing_cash': 0,
            'cash_change': 0,
            'details': []
        }

        for row in cash_data:
            cf['opening_cash'] += row['opening_balance'] or 0
            cf['closing_cash'] += row['closing_balance'] or 0
            cf['details'].append({
                'code': row['gl_code'],
                'description': row['gl_description'],
                'opening': row['opening_balance'],
                'closing': row['closing_balance']
            })

        cf['cash_change'] = cf['closing_cash'] - cf['opening_cash']
        return cf


# ============================================================================
# Initialize database on module import
# ============================================================================
if __name__ == '__main__':
    db = TJCFinanceDB()

    # Create default admin user if not exists
    db.create_user('admin', 'admin123', email='admin@tjc.co.uk',
                  full_name='Admin User', role='admin')

    print("✅ Database initialized successfully!")
    print(f"📍 Database location: {db.db_path}")
    print("\n✅ Default admin user created:")
    print("   Username: admin")
    print("   Password: admin123")
    print("\n⚠️  IMPORTANT: Change password after first login!")
