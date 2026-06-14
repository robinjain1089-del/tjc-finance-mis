"""
TJC Finance MIS - Phase 2
Expense Schedule Management & Intelligent Provisioning
"""

import pandas as pd
import numpy as np
from datetime import datetime
from fuzzywuzzy import fuzz
from fuzzywuzzy import process
import sqlite3

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect("tjc_finance_mis.db")
    conn.row_factory = sqlite3.Row
    return conn

def import_expense_schedule(period_id, df_expense):
    """Import expense schedule from detail transactions"""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        for _, row in df_expense.iterrows():
            cursor.execute('''
                INSERT INTO expense_schedule
                (period_id, gl_code, account_name, vendor_name, expense_amount, description)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                period_id,
                str(row.get('Ledger account', row.get('gl_code', ''))).strip()[:20],
                str(row.get('Account name', row.get('account_name', ''))).strip(),
                str(row.get('Vendor name', row.get('vendor_name', ''))).strip(),
                float(row.get('Amount', 0) or 0),
                str(row.get('Description', '')).strip()
            ))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error importing expense schedule: {e}")
        return False

def create_expense_pivot(period_id, df_expense_detail):
    """Create expense pivot: Account × Vendor with monthly breakdown"""
    try:
        # Extract month from Date
        df_expense_detail['Month'] = pd.to_datetime(df_expense_detail['Date']).dt.strftime('%Y-%m')
        df_expense_detail['Month_Abbr'] = pd.to_datetime(df_expense_detail['Date']).dt.strftime('%b')

        # Create pivot
        pivot_data = []
        for (account, vendor), group in df_expense_detail.groupby(['Account name', 'Vendor name'], as_index=False):
            row = {
                'Account': account,
                'Vendor': vendor if pd.notna(vendor) else 'Internal'
            }

            # Add monthly amounts
            for month in sorted(group['Month'].unique()):
                month_abbr = pd.to_datetime(month + '-01').strftime('%b')
                amount = group[group['Month'] == month]['Amount'].sum()
                row[month_abbr] = amount

            pivot_data.append(row)

        df_pivot = pd.DataFrame(pivot_data)

        # Ensure all months present
        months_order = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar']
        for month in months_order:
            if month not in df_pivot.columns:
                df_pivot[month] = 0.0
            else:
                df_pivot[month] = pd.to_numeric(df_pivot[month], errors='coerce').fillna(0)

        df_pivot = df_pivot[['Account', 'Vendor'] + months_order]
        df_pivot['Total'] = df_pivot[months_order].sum(axis=1)

        return df_pivot

    except Exception as e:
        print(f"Error creating expense pivot: {e}")
        return None

def match_vendors(current_vendors, previous_vendors, threshold=80):
    """
    Intelligently match vendors between months using fuzzy matching
    Handles name variations like "ABC Ltd" vs "ABC Limited"
    """
    matches = {}

    for current_vendor in current_vendors:
        if pd.isna(current_vendor):
            matches[current_vendor] = None
            continue

        # Try exact match first
        if current_vendor in previous_vendors:
            matches[current_vendor] = current_vendor
            continue

        # Fuzzy match
        best_match = process.extractOne(
            current_vendor,
            previous_vendors,
            scorer=fuzz.token_set_ratio
        )

        if best_match and best_match[1] >= threshold:
            matches[current_vendor] = best_match[0]
        else:
            matches[current_vendor] = None

    return matches

def align_expense_provisions(df_current_pivot, df_prev_pivot):
    """
    Match current month vendors to previous month
    Pull previous month provisions as reference
    """
    try:
        # Get unique vendors
        current_vendors = df_current_pivot['Vendor'].unique()
        prev_vendors = df_prev_pivot['Vendor'].unique()

        # Match vendors
        vendor_matches = match_vendors(current_vendors, prev_vendors)

        # Create mapping dict from previous pivot
        prev_prov_dict = {}
        for _, row in df_prev_pivot.iterrows():
            account = row['Account']
            vendor = row['Vendor']
            key = f"{account}|{vendor}"

            # Extract provision columns (assume last 12 columns are provisions in reverse order)
            provs = {
                'Feb': row.get('Feb_Prov', 0),
                'Jan': row.get('Jan_Prov', 0),
                'Dec': row.get('Dec_Prov', 0),
                'Nov': row.get('Nov_Prov', 0),
                'Oct': row.get('Oct_Prov', 0),
                'Sep': row.get('Sep_Prov', 0),
                'Aug': row.get('Aug_Prov', 0),
                'Jul': row.get('Jul_Prov', 0),
                'Jun': row.get('Jun_Prov', 0),
                'May': row.get('May_Prov', 0),
                'Apr': row.get('Apr_Prov', 0),
            }
            prev_prov_dict[key] = provs

        # Create result dataframe
        df_aligned = df_current_pivot.copy()

        # Add provision columns
        for month in ['Mar', 'Feb', 'Jan', 'Dec', 'Nov', 'Oct', 'Sep', 'Aug', 'Jul', 'Jun', 'May', 'Apr']:
            df_aligned[f'{month}_Prov'] = 0.0

        # Add metadata columns
        df_aligned['Matched_Vendor'] = None
        df_aligned['Match_Score'] = 0

        # Fill in provisions and metadata
        for idx, row in df_aligned.iterrows():
            account = row['Account']
            vendor = row['Vendor']

            # Get matched vendor from previous month
            matched_vendor = vendor_matches.get(vendor)
            df_aligned.at[idx, 'Matched_Vendor'] = matched_vendor

            if matched_vendor:
                key = f"{account}|{matched_vendor}"
                if key in prev_prov_dict:
                    provs = prev_prov_dict[key]
                    for month in ['Feb', 'Jan', 'Dec', 'Nov', 'Oct', 'Sep', 'Aug', 'Jul', 'Jun', 'May', 'Apr']:
                        df_aligned.at[idx, f'{month}_Prov'] = provs.get(month, 0)

                    # Set match score
                    if vendor and matched_vendor:
                        score = fuzz.token_set_ratio(vendor, matched_vendor)
                        df_aligned.at[idx, 'Match_Score'] = score

        # Calculate suggested provisions (average of last 3 months)
        df_aligned['Suggestion_Logic'] = 'Avg(Jan,Feb,Mar)'
        df_aligned['Mar_Prov_Suggested'] = (
            df_aligned['Jan'] +
            df_aligned['Feb'] +
            df_aligned['Mar']
        ) / 3

        return df_aligned

    except Exception as e:
        print(f"Error aligning provisions: {e}")
        return None

def add_expense_provision(period_id, gl_code, account_name, vendor_name, provision_amount, reason, created_by):
    """Add expense-level provision"""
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

def get_expense_provisions_for_period(period_id):
    """Get all expense provisions for a period"""
    conn = get_connection()
    df = pd.read_sql_query('''
        SELECT account_name, vendor_name, provision_amount, provision_reason, created_by, created_at
        FROM expense_provisions
        WHERE period_id = ?
        ORDER BY account_name, vendor_name
    ''', conn, params=(period_id,))
    conn.close()
    return df

def link_expense_to_gl(period_id, expense_provisions_df):
    """
    Link expense provisions back to GL level
    Aggregate expense provisions by GL code
    Update GL provisions table
    """
    try:
        # Group by GL code and sum provisions
        gl_provisions = expense_provisions_df.groupby('gl_code')['provision_amount'].sum().reset_index()
        gl_provisions.columns = ['gl_code', 'total_provision']

        # Insert into gl_provisions table
        conn = get_connection()
        cursor = conn.cursor()

        for _, row in gl_provisions.iterrows():
            cursor.execute('''
                INSERT INTO gl_provisions
                (period_id, gl_code, provision_amount, provision_type, description, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                period_id,
                row['gl_code'],
                row['total_provision'],
                'Expense_Aggregated',
                'Aggregated from expense provisions',
                'System'
            ))

        conn.commit()
        conn.close()
        return True

    except Exception as e:
        print(f"Error linking expense to GL: {e}")
        return False
