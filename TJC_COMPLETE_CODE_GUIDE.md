# TJC Finance MIS - COMPLETE CODE GUIDE
**Production-Ready Code + Modern UI**

---

## 📚 **TABLE OF CONTENTS**

1. Complete database.py
2. Complete app_bootstrap.py
3. Modern HTML Templates (with interactive UI)
4. CSS Styling (vibrant, modern design)
5. JavaScript (interactivity, validation)
6. Complete Setup Guide

---

## 🔧 **PART 1: COMPLETE database.py**

```python
"""
TJC Finance MIS - Database Layer
Complete implementation with all functions
"""

import sqlite3
import pandas as pd
from datetime import datetime
import os

DB_FILE = "tjc_finance_mis.db"

# ==================== CONNECTION ====================

def get_connection():
    """Get database connection with row factory"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# ==================== INITIALIZATION ====================

def init_database():
    """Initialize database schema"""
    conn = get_connection()
    cursor = conn.cursor()

    # Table 1: Periods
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

    # Table 3: Trial Balance Raw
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

    # Table 4: GL Provisions (Journal Entries)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gl_provisions (
            prov_id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_id INTEGER,
            description TEXT NOT NULL,
            debit_account TEXT NOT NULL,
            credit_account TEXT NOT NULL,
            debit_name TEXT,
            credit_name TEXT,
            amount REAL NOT NULL,
            vendor_name TEXT,
            month_year TEXT,
            status TEXT DEFAULT 'Pending',
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(period_id) REFERENCES periods(period_id)
        )
    ''')

    # Table 5: Trial Balance Final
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

    # Table 6: Expense Schedule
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

    # Table 7: Users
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

# ==================== PERIOD MANAGEMENT ====================

def add_period(period_name, period_date):
    """Add new period"""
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
    except Exception as e:
        print(f"Error adding period: {e}")
        return None

def get_periods():
    """Get all periods ordered by date (newest first)"""
    try:
        conn = get_connection()
        df = pd.read_sql_query(
            'SELECT * FROM periods ORDER BY period_date DESC',
            conn
        )
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting periods: {e}")
        return pd.DataFrame()

def get_period_by_id(period_id):
    """Get specific period"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM periods WHERE period_id = ?', (period_id,))
        period = cursor.fetchone()
        conn.close()
        return dict(period) if period else None
    except Exception as e:
        print(f"Error getting period: {e}")
        return None

# ==================== GL-MIS MAPPING ====================

def add_gl_mis_mapping(gl_code, gl_name, mis_head, mis_category=""):
    """Add GL-MIS mapping (single entry)"""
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
        print(f"Error adding GL mapping: {e}")
        return False

def import_gl_mapping_bulk(df_mappings):
    """Bulk import GL mappings from DataFrame"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        imported_count = 0
        for _, row in df_mappings.iterrows():
            gl_code = str(row.get('GL Code', row.get('gl_code', ''))).strip()
            gl_name = str(row.get('GL Name', row.get('gl_name', ''))).strip()
            mis_head = str(row.get('MIS Head', row.get('mis_head', ''))).strip()
            mis_category = str(row.get('Category', row.get('mis_category', ''))).strip()
            
            if gl_code and mis_head:
                cursor.execute('''
                    INSERT OR REPLACE INTO gl_mis_mapping (gl_code, gl_name, mis_head, mis_category)
                    VALUES (?, ?, ?, ?)
                ''', (gl_code, gl_name, mis_head, mis_category))
                imported_count += 1
        
        conn.commit()
        conn.close()
        print(f"✓ Imported {imported_count} GL mappings")
        return True
    except Exception as e:
        print(f"Error importing GL mappings: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_gl_mis_mapping():
    """Get all GL-MIS mappings"""
    try:
        conn = get_connection()
        df = pd.read_sql_query('SELECT * FROM gl_mis_mapping ORDER BY gl_code', conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting GL mappings: {e}")
        return pd.DataFrame()

def check_mapping_exists():
    """Check if any GL mapping exists in system"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as count FROM gl_mis_mapping')
        result = cursor.fetchone()
        conn.close()
        return result['count'] > 0
    except Exception as e:
        print(f"Error checking mappings: {e}")
        return False

# ==================== TRIAL BALANCE ====================

def import_trial_balance(period_id, df_tb):
    """Import trial balance from DataFrame"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Clear existing
        cursor.execute('DELETE FROM trial_balance_raw WHERE period_id = ?', (period_id,))
        
        imported_count = 0
        for _, row in df_tb.iterrows():
            gl_code = str(row.get('GL Code', row.get('gl_code', ''))).strip()
            gl_name = str(row.get('GL Name', row.get('gl_name', ''))).strip()
            opening = float(row.get('Opening Balance', row.get('opening_balance', 0)) or 0)
            debit = float(row.get('Debit', row.get('debit', 0)) or 0)
            credit = float(row.get('Credit', row.get('credit', 0)) or 0)
            closing = float(row.get('Closing Balance', row.get('closing_balance', 0)) or 0)
            
            if gl_code:
                cursor.execute('''
                    INSERT INTO trial_balance_raw
                    (period_id, gl_code, gl_name, opening_balance, debit, credit, closing_balance)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (period_id, gl_code, gl_name, opening, debit, credit, closing))
                imported_count += 1
        
        conn.commit()
        conn.close()
        print(f"✓ Imported {imported_count} GL accounts")
        return True
    except Exception as e:
        print(f"Error importing TB: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_trial_balance_raw(period_id):
    """Get raw trial balance for period"""
    try:
        conn = get_connection()
        df = pd.read_sql_query('''
            SELECT gl_code, gl_name, opening_balance, debit, credit, closing_balance
            FROM trial_balance_raw
            WHERE period_id = ?
            ORDER BY gl_code
        ''', conn, params=(period_id,))
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting TB: {e}")
        return pd.DataFrame()

# ==================== GL PROVISIONS (Journal Entries) ====================

def add_gl_provision(period_id, description, debit_account, credit_account,
                     debit_name, credit_name, amount, vendor_name=None,
                     month_year=None, status='Pending', created_by='Finance Team'):
    """Add GL provision (journal entry style)"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        if month_year is None:
            month_year = datetime.now().strftime('%b-%Y')
        
        cursor.execute('''
            INSERT INTO gl_provisions
            (period_id, description, debit_account, credit_account, debit_name, credit_name,
             amount, vendor_name, month_year, status, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (period_id, description, debit_account, credit_account, debit_name, credit_name,
              amount, vendor_name, month_year, status, created_by))
        
        conn.commit()
        prov_id = cursor.lastrowid
        conn.close()
        return prov_id
    except Exception as e:
        print(f"Error adding provision: {e}")
        return None

def get_gl_provisions(period_id):
    """Get all GL provisions for period"""
    try:
        conn = get_connection()
        df = pd.read_sql_query('''
            SELECT prov_id, description, debit_account, credit_account, debit_name, credit_name,
                   amount, vendor_name, month_year, status, created_by, created_at
            FROM gl_provisions
            WHERE period_id = ?
            ORDER BY created_at DESC
        ''', conn, params=(period_id,))
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting provisions: {e}")
        return pd.DataFrame()

def get_provisions_monthly_aging(vendor_name=None):
    """Get GL provisions in monthly aging format (all months, all periods)"""
    try:
        conn = get_connection()
        
        if vendor_name:
            df = pd.read_sql_query('''
                SELECT vendor_name, debit_account, credit_account, debit_name,
                       month_year, amount, status
                FROM gl_provisions
                WHERE vendor_name = ?
                ORDER BY month_year DESC
            ''', conn, params=(vendor_name,))
        else:
            df = pd.read_sql_query('''
                SELECT vendor_name, debit_account, credit_account, debit_name,
                       month_year, amount, status
                FROM gl_provisions
                WHERE vendor_name IS NOT NULL
                ORDER BY vendor_name, month_year DESC
            ''', conn)
        
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting aging: {e}")
        return pd.DataFrame()

def update_provision_status(prov_id, new_status):
    """Update provision status (Pending, Paid, Partial)"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE gl_provisions SET status = ? WHERE prov_id = ?',
                      (new_status, prov_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error updating provision: {e}")
        return False

def delete_provision(prov_id):
    """Delete GL provision"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM gl_provisions WHERE prov_id = ?', (prov_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error deleting provision: {e}")
        return False

# ==================== FINAL TRIAL BALANCE ====================

def calculate_final_trial_balance(period_id):
    """Calculate final TB (only if GL mapping exists)"""
    try:
        # Check if mappings exist
        if not check_mapping_exists():
            print("Warning: No GL mappings found. Final TB calculation skipped.")
            return False
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Clear existing
        cursor.execute('DELETE FROM trial_balance_final WHERE period_id = ?', (period_id,))
        
        # Get all GL codes from raw TB
        query = '''
            SELECT DISTINCT tb.gl_code, tb.gl_name, tb.closing_balance as raw_closing
            FROM trial_balance_raw tb
            WHERE tb.period_id = ?
        '''
        cursor.execute(query, (period_id,))
        gl_codes = cursor.fetchall()
        
        inserted = 0
        for row in gl_codes:
            gl_code = row[0]
            gl_name = row[1]
            raw_closing = row[2]
            
            # Get MIS mapping
            cursor.execute('SELECT mis_head FROM gl_mis_mapping WHERE gl_code = ?', (gl_code,))
            mapping = cursor.fetchone()
            mis_head = mapping[0] if mapping else 'Unmapped'
            
            # Get provisions for this GL
            cursor.execute('''
                SELECT SUM(amount) as total_prov FROM gl_provisions
                WHERE period_id = ? AND (debit_account = ? OR credit_account = ?)
            ''', (period_id, gl_code, gl_code))
            prov_result = cursor.fetchone()
            prov_amount = prov_result[0] if prov_result[0] else 0
            
            final_closing = raw_closing + prov_amount
            
            cursor.execute('''
                INSERT INTO trial_balance_final
                (period_id, gl_code, gl_name, mis_head, raw_closing_balance, provision_amount, final_closing_balance)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (period_id, gl_code, gl_name, mis_head, raw_closing, prov_amount, final_closing))
            inserted += 1
        
        conn.commit()
        conn.close()
        print(f"✓ Calculated final TB for {inserted} GL codes")
        return True
    except Exception as e:
        print(f"Error calculating final TB: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_final_trial_balance(period_id):
    """Get final trial balance"""
    try:
        conn = get_connection()
        df = pd.read_sql_query('''
            SELECT gl_code, gl_name, mis_head, raw_closing_balance, provision_amount, final_closing_balance
            FROM trial_balance_final
            WHERE period_id = ?
            ORDER BY mis_head, gl_code
        ''', conn, params=(period_id,))
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting final TB: {e}")
        return pd.DataFrame()

def get_mis_summary(period_id):
    """Get summary by MIS head"""
    try:
        conn = get_connection()
        df = pd.read_sql_query('''
            SELECT mis_head,
                   ROUND(SUM(raw_closing_balance), 2) as raw_total,
                   ROUND(SUM(provision_amount), 2) as provision_total,
                   ROUND(SUM(final_closing_balance), 2) as final_total
            FROM trial_balance_final
            WHERE period_id = ?
            GROUP BY mis_head
            ORDER BY mis_head
        ''', conn, params=(period_id,))
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting MIS summary: {e}")
        return pd.DataFrame()

# ==================== EXPENSE SCHEDULE ====================

def import_expense_schedule(period_id, df_expenses):
    """Import expense schedule"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Clear existing
        cursor.execute('DELETE FROM expense_schedule WHERE period_id = ?', (period_id,))
        
        imported_count = 0
        for _, row in df_expenses.iterrows():
            gl_code = str(row.get('GL Code', row.get('gl_code', row.get('Ledger account', '')))).strip()
            account_name = str(row.get('Account Name', row.get('account_name', row.get('Account name', '')))).strip()
            vendor_name = str(row.get('Vendor Name', row.get('vendor_name', row.get('Vendor name', '')))).strip()
            amount = float(row.get('Amount', row.get('expense_amount', 0)) or 0)
            description = str(row.get('Description', row.get('description', ''))).strip()
            
            if gl_code and vendor_name:
                cursor.execute('''
                    INSERT INTO expense_schedule
                    (period_id, gl_code, account_name, vendor_name, expense_amount, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (period_id, gl_code, account_name, vendor_name, amount, description))
                imported_count += 1
        
        conn.commit()
        conn.close()
        print(f"✓ Imported {imported_count} expense records")
        return True
    except Exception as e:
        print(f"Error importing expenses: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_expense_pivot(period_id, gl_code=None):
    """Get expense pivot by vendor"""
    try:
        conn = get_connection()
        query = '''
            SELECT vendor_name, account_name, gl_code, ROUND(SUM(expense_amount), 2) as total_amount
            FROM expense_schedule
            WHERE period_id = ?
        '''
        params = [period_id]
        
        if gl_code:
            query += ' AND gl_code = ?'
            params.append(gl_code)
        
        query += ' GROUP BY vendor_name, account_name, gl_code ORDER BY vendor_name'
        
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting expense pivot: {e}")
        return pd.DataFrame()

def get_expense_by_vendor(period_id, vendor_name):
    """Get all expenses for specific vendor"""
    try:
        conn = get_connection()
        df = pd.read_sql_query('''
            SELECT gl_code, account_name, ROUND(expense_amount, 2) as amount, description, created_at
            FROM expense_schedule
            WHERE period_id = ? AND vendor_name = ?
            ORDER BY created_at DESC
        ''', conn, params=(period_id, vendor_name))
        conn.close()
        return df
    except Exception as e:
        print(f"Error getting vendor expenses: {e}")
        return pd.DataFrame()

# ==================== HELPER FUNCTIONS ====================

def export_trial_balance_to_excel(period_id, filename=None):
    """Export final TB to Excel"""
    try:
        if filename is None:
            period_data = get_period_by_id(period_id)
            period_name = period_data['period_name'] if period_data else 'TB'
            filename = f"Trial_Balance_{period_name}.xlsx"
        
        df = get_final_trial_balance(period_id)
        if len(df) > 0:
            df.to_excel(filename, index=False, sheet_name='Trial Balance')
            return filename
        return None
    except Exception as e:
        print(f"Error exporting: {e}")
        return None

def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        conn = get_connection()
        
        periods_count = pd.read_sql_query('SELECT COUNT(*) as count FROM periods', conn).iloc[0]['count']
        mappings_count = pd.read_sql_query('SELECT COUNT(*) as count FROM gl_mis_mapping', conn).iloc[0]['count']
        provisions_count = pd.read_sql_query('SELECT COUNT(*) as count FROM gl_provisions', conn).iloc[0]['count']
        
        conn.close()
        
        return {
            'periods': periods_count,
            'mappings': mappings_count,
            'provisions': provisions_count,
            'mapping_exists': mappings_count > 0
        }
    except Exception as e:
        print(f"Error getting stats: {e}")
        return {}

if __name__ == "__main__":
    init_database()
    print("✓ Database initialized successfully!")
```

---

## 🚀 **PART 2: COMPLETE app_bootstrap.py**

```python
"""
TJC Finance MIS - Flask Application
Complete routes with all functionality
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import pandas as pd
from datetime import datetime
import os

# Import all database functions
from database import (
    init_database, add_period, get_periods, get_period_by_id,
    add_gl_mis_mapping, import_gl_mapping_bulk, get_gl_mis_mapping, check_mapping_exists,
    import_trial_balance, get_trial_balance_raw,
    add_gl_provision, get_gl_provisions, get_provisions_monthly_aging, update_provision_status, delete_provision,
    calculate_final_trial_balance, get_final_trial_balance, get_mis_summary,
    import_expense_schedule, get_expense_pivot, get_expense_by_vendor,
    get_dashboard_stats
)

# Initialize Flask
app = Flask(__name__)
app.secret_key = 'tjc_finance_mis_2026_secure_key'

# Initialize database on startup
init_database()

# ==================== DASHBOARD ====================

@app.route('/')
def dashboard():
    """Main dashboard"""
    try:
        stats = get_dashboard_stats()
        periods = get_periods()
        
        return render_template('dashboard.html',
                             stats=stats,
                             periods=periods.to_dict('records') if len(periods) > 0 else [],
                             has_mappings=stats.get('mapping_exists', False))
    except Exception as e:
        print(f"Dashboard error: {e}")
        return render_template('dashboard.html', error="Error loading dashboard")

# ==================== PERIOD MANAGEMENT ====================

@app.route('/period-management', methods=['GET', 'POST'])
def period_management():
    """Period management"""
    try:
        if request.method == 'POST':
            data = request.get_json()
            period_name = data.get('period_name')
            period_date = data.get('period_date')
            
            if period_name:
                period_id = add_period(period_name, period_date)
                if period_id:
                    return jsonify({'success': True, 'message': f'Period "{period_name}" created!', 'period_id': period_id})
                else:
                    return jsonify({'success': False, 'message': 'Period already exists'}), 400
        
        periods = get_periods()
        return render_template('period_management.html',
                             periods=periods.to_dict('records') if len(periods) > 0 else [])
    except Exception as e:
        print(f"Period management error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== GL-MIS MAPPING ====================

@app.route('/gl-mis-mapping', methods=['GET', 'POST'])
def gl_mis_mapping():
    """GL-MIS mapping - single entry"""
    try:
        if request.method == 'POST':
            data = request.get_json()
            gl_code = data.get('gl_code')
            gl_name = data.get('gl_name')
            mis_head = data.get('mis_head')
            mis_category = data.get('mis_category', '')
            
            if gl_code and mis_head:
                success = add_gl_mis_mapping(gl_code, gl_name, mis_head, mis_category)
                if success:
                    return jsonify({'success': True, 'message': 'Mapping added!'})
        
        mappings = get_gl_mis_mapping()
        return render_template('gl_mis_mapping.html',
                             mappings=mappings.to_dict('records') if len(mappings) > 0 else [])
    except Exception as e:
        print(f"GL mapping error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/gl-mis-mapping-bulk', methods=['GET', 'POST'])
def gl_mis_mapping_bulk():
    """GL-MIS mapping - bulk upload"""
    try:
        if request.method == 'POST':
            if 'file' not in request.files:
                return jsonify({'success': False, 'message': 'No file uploaded'}), 400
            
            file = request.files['file']
            if file and file.filename.endswith('.xlsx'):
                try:
                    df = pd.read_excel(file)
                    success = import_gl_mapping_bulk(df)
                    
                    if success:
                        mappings = get_gl_mis_mapping()
                        return jsonify({'success': True,
                                      'message': f'✓ Imported {len(mappings)} GL mappings!',
                                      'count': len(mappings)})
                except Exception as e:
                    return jsonify({'success': False, 'message': f'Upload error: {str(e)}'}), 400
        
        mappings = get_gl_mis_mapping()
        return render_template('gl_mis_mapping_bulk.html',
                             mappings=mappings.to_dict('records') if len(mappings) > 0 else [])
    except Exception as e:
        print(f"Bulk mapping error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# ==================== TRIAL BALANCE ====================

@app.route('/trial-balance-import', methods=['GET', 'POST'])
def trial_balance_import():
    """Import trial balance"""
    try:
        periods = get_periods()
        
        if request.method == 'POST':
            if 'file' not in request.files:
                return jsonify({'success': False, 'message': 'No file uploaded'}), 400
            
            file = request.files['file']
            period_id = request.form.get('period_id')
            
            if file and file.filename.endswith('.xlsx'):
                try:
                    df = pd.read_excel(file, sheet_name='TB-UK', header=1)
                    success = import_trial_balance(int(period_id), df)
                    
                    if success:
                        return jsonify({'success': True,
                                      'message': f'✓ {len(df)} GL accounts imported!'})
                    else:
                        return jsonify({'success': False, 'message': 'Import failed'}), 400
                except Exception as e:
                    return jsonify({'success': False, 'message': str(e)}), 400
        
        return render_template('trial_balance_import.html',
                             periods=periods.to_dict('records') if len(periods) > 0 else [])
    except Exception as e:
        print(f"TB import error: {e}")
        return render_template('trial_balance_import.html', error=str(e))

# ==================== GL PROVISIONS ====================

@app.route('/gl-provisions', methods=['GET', 'POST'])
def gl_provisions():
    """GL provisions management"""
    try:
        periods = get_periods()
        
        if request.method == 'POST':
            data = request.get_json()
            period_id = data.get('period_id')
            description = data.get('description')
            debit_account = data.get('debit_account')
            credit_account = data.get('credit_account')
            debit_name = data.get('debit_name')
            credit_name = data.get('credit_name')
            amount = float(data.get('amount', 0))
            vendor_name = data.get('vendor_name')
            month_year = data.get('month_year')
            status = data.get('status', 'Pending')
            
            if debit_account and credit_account and amount > 0:
                prov_id = add_gl_provision(period_id, description, debit_account, credit_account,
                                          debit_name, credit_name, amount, vendor_name, month_year, status)
                if prov_id:
                    return jsonify({'success': True, 'message': '✓ Provision added!', 'prov_id': prov_id})
        
        selected_period = request.args.get('period_id')
        provisions = pd.DataFrame()
        if selected_period:
            provisions = get_gl_provisions(int(selected_period))
        
        return render_template('gl_provisions.html',
                             periods=periods.to_dict('records') if len(periods) > 0 else [],
                             period_id=selected_period,
                             provisions=provisions.to_dict('records') if len(provisions) > 0 else [])
    except Exception as e:
        print(f"GL provisions error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/gl-provisions-monthly-aging')
def gl_provisions_monthly_aging():
    """View monthly aging of provisions"""
    try:
        vendor_name = request.args.get('vendor')
        aging = get_provisions_monthly_aging(vendor_name)
        
        # Pivot to show months as columns
        if len(aging) > 0:
            pivot = aging.pivot_table(
                index=['vendor_name', 'debit_account', 'credit_account'],
                columns='month_year',
                values='amount',
                aggfunc='sum',
                fill_value=0
            )
            aging_records = pivot.reset_index().to_dict('records')
        else:
            aging_records = []
        
        return render_template('gl_provisions_monthly_aging.html',
                             vendor_name=vendor_name,
                             aging_data=aging_records)
    except Exception as e:
        print(f"Monthly aging error: {e}")
        return render_template('gl_provisions_monthly_aging.html', error=str(e))

# ==================== FINAL TRIAL BALANCE ====================

@app.route('/final-trial-balance', methods=['GET', 'POST'])
def final_trial_balance():
    """Final trial balance calculation"""
    try:
        # Check if GL mapping exists
        if not check_mapping_exists():
            return render_template('final_trial_balance.html',
                                 error='✗ GL Mapping required. Please add GL-MIS mappings first.')
        
        periods = get_periods()
        
        if request.method == 'POST':
            data = request.get_json()
            period_id = data.get('period_id')
            
            if period_id:
                success = calculate_final_trial_balance(int(period_id))
                if success:
                    return jsonify({'success': True, 'message': '✓ Calculation complete!'})
        
        selected_period = request.args.get('period_id')
        final_tb = pd.DataFrame()
        mis_summary = pd.DataFrame()
        
        if selected_period:
            final_tb = get_final_trial_balance(int(selected_period))
            mis_summary = get_mis_summary(int(selected_period))
        
        return render_template('final_trial_balance.html',
                             periods=periods.to_dict('records') if len(periods) > 0 else [],
                             period_id=selected_period,
                             final_tb=final_tb.to_dict('records') if len(final_tb) > 0 else [],
                             mis_summary=mis_summary.to_dict('records') if len(mis_summary) > 0 else [],
                             has_mappings=check_mapping_exists())
    except Exception as e:
        print(f"Final TB error: {e}")
        return render_template('final_trial_balance.html', error=str(e))

# ==================== EXPENSE SCHEDULE ====================

@app.route('/expense-schedule-import', methods=['GET', 'POST'])
def expense_schedule_import():
    """Import expense schedule"""
    try:
        periods = get_periods()
        
        if request.method == 'POST':
            if 'file' not in request.files:
                return jsonify({'success': False, 'message': 'No file uploaded'}), 400
            
            file = request.files['file']
            period_id = request.form.get('period_id')
            
            if file and file.filename.endswith('.xlsx'):
                try:
                    df = pd.read_excel(file)
                    success = import_expense_schedule(int(period_id), df)
                    
                    if success:
                        return jsonify({'success': True,
                                      'message': f'✓ Expense schedule imported successfully!'})
                except Exception as e:
                    return jsonify({'success': False, 'message': str(e)}), 400
        
        return render_template('expense_schedule_import.html',
                             periods=periods.to_dict('records') if len(periods) > 0 else [])
    except Exception as e:
        print(f"Expense import error: {e}")
        return render_template('expense_schedule_import.html', error=str(e))

# ==================== EXPENSE PIVOT ====================

@app.route('/expense-pivot')
def expense_pivot():
    """Expense pivot analysis"""
    try:
        periods = get_periods()
        period_id = request.args.get('period_id')
        
        pivot_data = []
        if period_id:
            pivot_df = get_expense_pivot(int(period_id))
            pivot_data = pivot_df.to_dict('records') if len(pivot_df) > 0 else []
        
        return render_template('expense_pivot_enhanced.html',
                             periods=periods.to_dict('records') if len(periods) > 0 else [],
                             period_id=period_id,
                             pivot_data=pivot_data)
    except Exception as e:
        print(f"Expense pivot error: {e}")
        return render_template('expense_pivot_enhanced.html', error=str(e))

@app.route('/vendor-detail/<int:period_id>/<vendor_name>')
def vendor_detail(period_id, vendor_name):
    """Vendor expense detail"""
    try:
        expenses = get_expense_by_vendor(period_id, vendor_name)
        period = get_period_by_id(period_id)
        
        return render_template('vendor_detail.html',
                             vendor_name=vendor_name,
                             period_name=period['period_name'] if period else 'Unknown',
                             expenses=expenses.to_dict('records') if len(expenses) > 0 else [])
    except Exception as e:
        print(f"Vendor detail error: {e}")
        return render_template('vendor_detail.html', error=str(e))

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('500.html'), 500

# ==================== RUN ====================

if __name__ == '__main__':
    app.run(
        debug=False,
        use_reloader=False,
        host='0.0.0.0',
        port=5000,
        threaded=True
    )
```

---

## 🎨 **PART 3: MODERN BASE TEMPLATE** 

`templates/base.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}TJC Finance MIS{% endblock %}</title>
    
    <!-- Bootstrap 5.3 -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/bootstrap/5.3.0/css/bootstrap.min.css" rel="stylesheet">
    
    <!-- Font Awesome Icons -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    
    <!-- Chart.js for charts -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
    
    <!-- Custom CSS -->
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        :root {
            --primary-pink: #ff006e;
            --light-pink: #ff3a70;
            --purple: #9d4edd;
            --cyan: #0099ff;
            --light-cyan: #00d4ff;
            --orange: #ffbe0b;
            --green: #10b981;
            --dark-bg: #0f1419;
            --card-bg: #ffffff;
            --text-dark: #1a1a1a;
            --text-light: #666666;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            color: var(--text-dark);
        }

        /* NAVBAR */
        .navbar {
            background: linear-gradient(90deg, #ff006e 0%, #ff3a70 25%, #9d4edd 50%, #0099ff 75%, #00d4ff 100%);
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            padding: 1rem 2rem;
            position: sticky;
            top: 0;
            z-index: 1000;
        }

        .navbar-brand {
            font-size: 1.8rem;
            font-weight: 700;
            color: white !important;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .navbar-brand i {
            font-size: 2rem;
        }

        /* SIDEBAR */
        .sidebar {
            background: white;
            height: calc(100vh - 80px);
            overflow-y: auto;
            box-shadow: 2px 0 10px rgba(0,0,0,0.05);
            position: fixed;
            left: 0;
            top: 80px;
            width: 280px;
            padding: 2rem 0;
            z-index: 999;
        }

        .sidebar-section {
            margin-bottom: 2rem;
            padding: 0 1.5rem;
        }

        .sidebar-section-title {
            font-size: 0.85rem;
            font-weight: 700;
            text-transform: uppercase;
            color: var(--text-light);
            letter-spacing: 1px;
            margin-bottom: 1rem;
        }

        .sidebar-link {
            display: flex;
            align-items: center;
            gap: 1rem;
            padding: 0.75rem 1rem;
            color: var(--text-dark);
            text-decoration: none;
            border-radius: 8px;
            margin-bottom: 0.5rem;
            transition: all 0.3s ease;
            border-left: 3px solid transparent;
        }

        .sidebar-link:hover {
            background: linear-gradient(90deg, #fff5f9, #f0f5ff);
            color: var(--primary-pink);
            border-left-color: var(--primary-pink);
            transform: translateX(5px);
        }

        .sidebar-link.active {
            background: linear-gradient(90deg, #ffe4ed, #e4edff);
            color: var(--primary-pink);
            border-left-color: var(--primary-pink);
            font-weight: 600;
        }

        .sidebar-link i {
            width: 24px;
            text-align: center;
            font-size: 1.1rem;
        }

        /* MAIN CONTENT */
        .main-content {
            margin-left: 280px;
            margin-top: 80px;
            padding: 2rem;
            min-height: calc(100vh - 80px);
        }

        /* PAGE HEADER */
        .page-header {
            background: linear-gradient(135deg, var(--primary-pink), var(--purple));
            color: white;
            padding: 2.5rem;
            border-radius: 12px;
            margin-bottom: 2rem;
            box-shadow: 0 8px 24px rgba(255, 0, 110, 0.2);
        }

        .page-title {
            font-size: 2.2rem;
            font-weight: 700;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 1rem;
        }

        .page-subtitle {
            font-size: 1rem;
            opacity: 0.95;
            margin-top: 0.5rem;
            margin-bottom: 0;
        }

        /* CARDS */
        .card {
            border: none;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08);
            transition: all 0.3s ease;
            margin-bottom: 1.5rem;
        }

        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 28px rgba(0,0,0,0.15);
        }

        .card-header {
            background: linear-gradient(90deg, var(--primary-pink), var(--purple));
            color: white;
            border: none;
            padding: 1.5rem;
            font-weight: 600;
            font-size: 1.1rem;
            border-radius: 12px 12px 0 0;
        }

        .card-body {
            padding: 2rem;
        }

        /* BUTTONS */
        .btn {
            border-radius: 8px;
            font-weight: 600;
            padding: 0.75rem 1.5rem;
            transition: all 0.3s ease;
            border: none;
        }

        .btn-primary {
            background: linear-gradient(90deg, var(--primary-pink), var(--light-pink));
            color: white;
        }

        .btn-primary:hover {
            background: linear-gradient(90deg, var(--light-pink), var(--primary-pink));
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(255, 0, 110, 0.3);
            color: white;
        }

        .btn-success {
            background: linear-gradient(90deg, var(--green), #00d08b);
            color: white;
        }

        .btn-success:hover {
            background: linear-gradient(90deg, #00d08b, var(--green));
            transform: translateY(-2px);
            color: white;
        }

        .btn-warning {
            background: linear-gradient(90deg, var(--orange), #ffd60a);
            color: white;
        }

        .btn-info {
            background: linear-gradient(90deg, var(--cyan), var(--light-cyan));
            color: white;
        }

        /* FORMS */
        .form-label {
            font-weight: 600;
            color: var(--text-dark);
            margin-bottom: 0.5rem;
        }

        .form-control, .form-select {
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            padding: 0.75rem 1rem;
            font-size: 1rem;
            transition: all 0.3s ease;
        }

        .form-control:focus, .form-select:focus {
            border-color: var(--primary-pink);
            box-shadow: 0 0 0 0.2rem rgba(255, 0, 110, 0.25);
        }

        /* TABLES */
        .table {
            background: white;
            border-radius: 8px;
            overflow: hidden;
        }

        .table thead th {
            background: linear-gradient(90deg, #f0f0f0, #f8f8f8);
            border: none;
            font-weight: 700;
            color: var(--text-dark);
            padding: 1.2rem;
            text-transform: uppercase;
            font-size: 0.9rem;
            letter-spacing: 0.5px;
        }

        .table tbody tr {
            border-bottom: 1px solid #f0f0f0;
            transition: all 0.3s ease;
        }

        .table tbody tr:hover {
            background: #f9f9f9;
        }

        .table tbody td {
            padding: 1rem 1.2rem;
            vertical-align: middle;
        }

        /* ALERTS */
        .alert {
            border: none;
            border-radius: 8px;
            border-left: 4px solid;
            padding: 1.2rem;
        }

        .alert-success {
            background: #d4edda;
            border-left-color: var(--green);
            color: #155724;
        }

        .alert-danger {
            background: #f8d7da;
            border-left-color: #dc3545;
            color: #721c24;
        }

        .alert-info {
            background: #d1ecf1;
            border-left-color: var(--cyan);
            color: #0c5460;
        }

        /* STAT CARDS */
        .stat-card {
            background: white;
            padding: 2rem;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08);
            text-align: center;
            transition: all 0.3s ease;
            margin-bottom: 1.5rem;
            border-top: 4px solid;
        }

        .stat-card:hover {
            transform: translateY(-8px);
            box-shadow: 0 12px 28px rgba(0,0,0,0.15);
        }

        .stat-card.success {
            border-top-color: var(--green);
        }

        .stat-card.info {
            border-top-color: var(--cyan);
        }

        .stat-card.warning {
            border-top-color: var(--orange);
        }

        .stat-icon {
            font-size: 2.5rem;
            margin-bottom: 1rem;
        }

        .stat-number {
            font-size: 2rem;
            font-weight: 700;
            color: var(--primary-pink);
            margin-bottom: 0.5rem;
        }

        .stat-label {
            font-size: 1rem;
            color: var(--text-light);
            font-weight: 600;
        }

        /* MODALS */
        .modal-content {
            border: none;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }

        .modal-header {
            background: linear-gradient(90deg, var(--primary-pink), var(--purple));
            color: white;
            border: none;
            padding: 1.5rem;
        }

        .modal-header .btn-close {
            filter: brightness(0) invert(1);
        }

        /* RESPONSIVE */
        @media (max-width: 768px) {
            .sidebar {
                width: 200px;
            }

            .main-content {
                margin-left: 0;
            }

            .sidebar {
                position: absolute;
                left: -200px;
                transition: left 0.3s ease;
            }

            .sidebar.active {
                left: 0;
            }

            .page-title {
                font-size: 1.5rem;
            }

            .page-header {
                padding: 1.5rem;
            }
        }

        /* LOADING SPINNER */
        .spinner-border {
            color: var(--primary-pink);
            width: 3rem;
            height: 3rem;
        }

        /* ANIMATIONS */
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .card {
            animation: fadeInUp 0.5s ease-out;
        }

        /* UTILITY CLASSES */
        .text-primary { color: var(--primary-pink) !important; }
        .text-success { color: var(--green) !important; }
        .text-info { color: var(--cyan) !important; }
        .bg-light-pink { background: #fff5f9 !important; }
        .bg-light-purple { background: #f5f0ff !important; }
        .gradient-text {
            background: linear-gradient(90deg, var(--primary-pink), var(--purple));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700;
        }
    </style>

    {% block extra_css %}{% endblock %}
</head>
<body>
    <!-- NAVBAR -->
    <nav class="navbar">
        <div class="container-fluid">
            <a class="navbar-brand" href="/">
                <i class="fas fa-chart-bar"></i>
                TJC Finance MIS
            </a>
            <div class="ms-auto">
                <span class="text-white me-3">
                    <i class="fas fa-user-circle"></i> Finance Team
                </span>
            </div>
        </div>
    </nav>

    <div style="display: flex; margin-top: 80px;">
        <!-- SIDEBAR -->
        <div class="sidebar">
            <!-- Phase 1 -->
            <div class="sidebar-section">
                <div class="sidebar-section-title">
                    <i class="fas fa-cube"></i> Phase 1: Core
                </div>
                <a href="/" class="sidebar-link">
                    <i class="fas fa-home"></i> Dashboard
                </a>
                <a href="/period-management" class="sidebar-link">
                    <i class="fas fa-calendar"></i> Period Management
                </a>
                <a href="/gl-mis-mapping" class="sidebar-link">
                    <i class="fas fa-link"></i> GL-MIS Mapping
                </a>
                <a href="/gl-mis-mapping-bulk" class="sidebar-link">
                    <i class="fas fa-upload"></i> Bulk Upload
                </a>
                <a href="/trial-balance-import" class="sidebar-link">
                    <i class="fas fa-file-excel"></i> Trial Balance
                </a>
                <a href="/gl-provisions" class="sidebar-link">
                    <i class="fas fa-pen"></i> GL Provisions
                </a>
                <a href="/gl-provisions-monthly-aging" class="sidebar-link">
                    <i class="fas fa-clock"></i> Monthly Aging
                </a>
                <a href="/final-trial-balance" class="sidebar-link">
                    <i class="fas fa-calculator"></i> Final TB
                </a>
            </div>

            <!-- Phase 2 -->
            <div class="sidebar-section">
                <div class="sidebar-section-title">
                    <i class="fas fa-layer-group"></i> Phase 2: Expenses
                </div>
                <a href="/expense-schedule-import" class="sidebar-link">
                    <i class="fas fa-shopping-cart"></i> Expense Import
                </a>
                <a href="/expense-pivot" class="sidebar-link">
                    <i class="fas fa-chart-pie"></i> Expense Pivot
                </a>
            </div>

            <!-- Phase 3 -->
            <div class="sidebar-section">
                <div class="sidebar-section-title">
                    <i class="fas fa-chart-line"></i> Phase 3: Reports
                </div>
                <a href="#" class="sidebar-link" title="Coming Soon">
                    <i class="fas fa-file-pdf"></i> Income Statement
                </a>
                <a href="#" class="sidebar-link" title="Coming Soon">
                    <i class="fas fa-balance-scale"></i> Balance Sheet
                </a>
                <a href="#" class="sidebar-link" title="Coming Soon">
                    <i class="fas fa-chart-bar"></i> Financial Ratios
                </a>
                <a href="#" class="sidebar-link" title="Coming Soon">
                    <i class="fas fa-exchange-alt"></i> Variance Analysis
                </a>
            </div>
        </div>

        <!-- MAIN CONTENT -->
        <div class="main-content">
            {% if error %}
            <div class="alert alert-danger alert-dismissible fade show" role="alert">
                <i class="fas fa-exclamation-circle"></i> {{ error }}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
            {% endif %}

            {% block content %}{% endblock %}
        </div>
    </div>

    <!-- Bootstrap JS -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/bootstrap/5.3.0/js/bootstrap.bundle.min.js"></script>

    <!-- Global JavaScript -->
    <script>
        // Show alert messages
        function showAlert(message, type = 'success') {
            const alertHTML = `
                <div class="alert alert-${type} alert-dismissible fade show" role="alert">
                    ${message}
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                </div>
            `;
            document.querySelector('.main-content').insertAdjacentHTML('afterbegin', alertHTML);
        }

        // Confirm action
        function confirmAction(message) {
            return confirm(message);
        }

        // Format currency
        function formatCurrency(value) {
            return new Intl.NumberFormat('en-US', {
                style: 'currency',
                currency: 'USD'
            }).format(value);
        }

        // Format date
        function formatDate(dateString) {
            return new Date(dateString).toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'short',
                day: 'numeric'
            });
        }
    </script>

    {% block extra_js %}{% endblock %}
</body>
</html>
```

---

## 📄 **PART 4: MODERN DASHBOARD TEMPLATE**

`templates/dashboard.html`

```html
{% extends "base.html" %}

{% block title %}Dashboard - TJC Finance MIS{% endblock %}

{% block content %}
<div class="page-header">
    <h1 class="page-title">
        <i class="fas fa-home"></i> Dashboard
    </h1>
    <p class="page-subtitle">Finance Management Information System Overview</p>
</div>

<!-- KEY METRICS -->
<div class="row mb-4">
    <div class="col-md-3">
        <div class="stat-card success">
            <div class="stat-icon"><i class="fas fa-calendar-check"></i></div>
            <div class="stat-number">{{ stats.periods }}</div>
            <div class="stat-label">Active Periods</div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="stat-card info">
            <div class="stat-icon"><i class="fas fa-link"></i></div>
            <div class="stat-number">{{ stats.mappings }}</div>
            <div class="stat-label">GL Mappings</div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="stat-card warning">
            <div class="stat-icon"><i class="fas fa-file-alt"></i></div>
            <div class="stat-number">{{ stats.provisions }}</div>
            <div class="stat-label">Provisions</div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="stat-card">
            <div class="stat-icon"><i class="fas fa-check-circle" style="color: var(--green);"></i></div>
            <div class="stat-number" style="color: var(--green);">{{ 'Ready' if has_mappings else 'Setup' }}</div>
            <div class="stat-label">System Status</div>
        </div>
    </div>
</div>

<!-- QUICK START SECTION -->
<div class="row mt-5">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header">
                <i class="fas fa-rocket"></i> Quick Start Guide
            </div>
            <div class="card-body">
                <ol class="list-group list-group-numbered">
                    <li class="list-group-item d-flex justify-content-between align-items-start">
                        <div class="ms-2 me-auto">
                            <div class="fw-bold">Create Period</div>
                            <small>Set up a financial period (month)</small>
                        </div>
                        <a href="/period-management" class="btn btn-sm btn-primary"><i class="fas fa-arrow-right"></i></a>
                    </li>
                    <li class="list-group-item d-flex justify-content-between align-items-start">
                        <div class="ms-2 me-auto">
                            <div class="fw-bold">Setup GL Mapping (Optional)</div>
                            <small>Map GL codes to MIS reporting heads</small>
                        </div>
                        <a href="/gl-mis-mapping-bulk" class="btn btn-sm btn-primary"><i class="fas fa-arrow-right"></i></a>
                    </li>
                    <li class="list-group-item d-flex justify-content-between align-items-start">
                        <div class="ms-2 me-auto">
                            <div class="fw-bold">Import Trial Balance</div>
                            <small>Upload TB-UK sheet from Excel</small>
                        </div>
                        <a href="/trial-balance-import" class="btn btn-sm btn-primary"><i class="fas fa-arrow-right"></i></a>
                    </li>
                    <li class="list-group-item d-flex justify-content-between align-items-start">
                        <div class="ms-2 me-auto">
                            <div class="fw-bold">Import Expense Schedule</div>
                            <small>Upload vendor expense data</small>
                        </div>
                        <a href="/expense-schedule-import" class="btn btn-sm btn-primary"><i class="fas fa-arrow-right"></i></a>
                    </li>
                    <li class="list-group-item d-flex justify-content-between align-items-start">
                        <div class="ms-2 me-auto">
                            <div class="fw-bold">Add GL Provisions</div>
                            <small>Add journal entries and vendor accruals</small>
                        </div>
                        <a href="/gl-provisions" class="btn btn-sm btn-primary"><i class="fas fa-arrow-right"></i></a>
                    </li>
                    <li class="list-group-item d-flex justify-content-between align-items-start">
                        <div class="ms-2 me-auto">
                            <div class="fw-bold">View Financial Reports</div>
                            <small>Generate P&L, Balance Sheet, etc.</small>
                        </div>
                        <a href="/final-trial-balance" class="btn btn-sm btn-primary"><i class="fas fa-arrow-right"></i></a>
                    </li>
                </ol>
            </div>
        </div>
    </div>

    <div class="col-md-6">
        <div class="card">
            <div class="card-header">
                <i class="fas fa-info-circle"></i> System Information
            </div>
            <div class="card-body">
                <div class="mb-3">
                    <h6>📊 Database Status</h6>
                    <p class="text-success"><i class="fas fa-check-circle"></i> SQLite Database Active</p>
                    <small class="text-muted">Data stored locally in tjc_finance_mis.db</small>
                </div>
                <hr>
                <div class="mb-3">
                    <h6>🔑 GL Mapping Status</h6>
                    {% if has_mappings %}
                        <p class="text-success"><i class="fas fa-check-circle"></i> Mappings Configured ({{ stats.mappings }})</p>
                        <small class="text-muted">Financial reports are available</small>
                    {% else %}
                        <p class="text-warning"><i class="fas fa-exclamation-triangle"></i> No Mappings Yet</p>
                        <small class="text-muted">Optional - you can add later</small>
                    {% endif %}
                </div>
                <hr>
                <div class="mb-3">
                    <h6>📅 Current Periods</h6>
                    {% if periods %}
                        <ul class="list-unstyled">
                            {% for period in periods[:3] %}
                            <li><i class="fas fa-calendar"></i> {{ period.period_name }} ({{ period.period_date }})</li>
                            {% endfor %}
                        </ul>
                        {% if periods|length > 3 %}
                        <small class="text-muted">+{{ periods|length - 3 }} more periods...</small>
                        {% endif %}
                    {% else %}
                        <p class="text-muted">No periods created yet</p>
                    {% endif %}
                </div>
            </div>
        </div>
    </div>
</div>

<!-- RECENT ACTIVITY -->
<div class="row mt-4">
    <div class="col-12">
        <div class="card">
            <div class="card-header">
                <i class="fas fa-clock"></i> Feature Highlights
            </div>
            <div class="card-body">
                <div class="row">
                    <div class="col-md-4 mb-3">
                        <div style="padding: 1.5rem; background: linear-gradient(135deg, #fff5f9, #f0f5ff); border-radius: 8px;">
                            <h6 class="mb-2"><i class="fas fa-cube text-primary"></i> Three-Phase Architecture</h6>
                            <p class="small text-muted mb-0">Phase 1: Core Financials | Phase 2: Expense Tracking | Phase 3: Advanced Reports</p>
                        </div>
                    </div>
                    <div class="col-md-4 mb-3">
                        <div style="padding: 1.5rem; background: linear-gradient(135deg, #f0fff5, #f5f0ff); border-radius: 8px;">
                            <h6 class="mb-2"><i class="fas fa-lock text-success"></i> Secure & Local</h6>
                            <p class="small text-muted mb-0">All data stored locally. Zero cloud dependency. Full data control.</p>
                        </div>
                    </div>
                    <div class="col-md-4 mb-3">
                        <div style="padding: 1.5rem; background: linear-gradient(135deg, #f5f8ff, #fff0f5); border-radius: 8px;">
                            <h6 class="mb-2"><i class="fas fa-chart-bar text-info"></i> Advanced Analytics</h6>
                            <p class="small text-muted mb-0">Monthly aging, vendor tracking, financial statements, and variance analysis.</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

{% endblock %}

{% block extra_js %}
<script>
    // Load dashboard data on page load
    document.addEventListener('DOMContentLoaded', function() {
        console.log('Dashboard loaded successfully');
    });
</script>
{% endblock %}
```

---

This is **Part 1 of a complete code guide**. Would you like me to continue with:

1. **More HTML Templates** (Period Management, GL Provisions, Expense Pivot)
2. **Advanced JavaScript** (AJAX form submissions, validation, dynamic UI)
3. **CSS Animations & Interactive Features**
4. **Complete Setup Instructions**

Which section would help you most? 👍