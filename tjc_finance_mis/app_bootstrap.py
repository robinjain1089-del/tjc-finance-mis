"""
TJC FINANCE MIS PLATFORM - Bootstrap Version
Professional Web Application with Modern UI
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import pandas as pd
from datetime import datetime
import os
import sqlite3

# Import database functions
from database import (
    init_database, add_period, get_periods, add_gl_mis_mapping,
    get_gl_mis_mapping, import_trial_balance, add_gl_provision,
    calculate_final_trial_balance, get_final_trial_balance,
    get_mis_summary, import_expense_schedule, get_expense_pivot,
    add_expense_provision, get_expense_provisions, get_financial_summary
)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'tjc_finance_mis_secret_key_2026'

# Initialize database
init_database()

# ==================== ROUTES ====================

@app.route('/')
def dashboard():
    """Main dashboard"""
    periods = get_periods()
    gl_mappings = get_gl_mis_mapping()

    stats = {
        'total_periods': len(periods),
        'total_mappings': len(gl_mappings),
        'latest_period': periods.iloc[0]['period_name'] if len(periods) > 0 else 'None'
    }

    return render_template('dashboard.html', stats=stats, periods=periods.to_dict('records'))

@app.route('/period-management', methods=['GET', 'POST'])
def period_management():
    """Manage periods"""
    if request.method == 'POST':
        data = request.get_json()
        period_name = data.get('period_name')
        period_date = data.get('period_date')

        if period_name:
            period_id = add_period(period_name, period_date)
            if period_id:
                return jsonify({'success': True, 'message': f'Period "{period_name}" created!'})
            else:
                return jsonify({'success': False, 'message': 'Period already exists'}), 400

    periods = get_periods()
    return render_template('period_management.html', periods=periods.to_dict('records'))

@app.route('/gl-mis-mapping', methods=['GET', 'POST'])
def gl_mis_mapping():
    """GL-MIS Mapping"""
    if request.method == 'POST':
        data = request.get_json()
        gl_code = data.get('gl_code')
        gl_name = data.get('gl_name')
        mis_head = data.get('mis_head')
        mis_category = data.get('mis_category', '')

        if gl_code and mis_head:
            add_gl_mis_mapping(gl_code, gl_name, mis_head, mis_category)
            return jsonify({'success': True, 'message': 'Mapping added!'})

    mappings = get_gl_mis_mapping()
    return render_template('gl_mis_mapping.html', mappings=mappings.to_dict('records'))

@app.route('/trial-balance-import', methods=['GET', 'POST'])
def trial_balance_import():
    """Import trial balance"""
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
                    return jsonify({'success': True, 'message': f'{len(df)} GL accounts imported!'})
                else:
                    return jsonify({'success': False, 'message': 'Import failed'}), 400
            except Exception as e:
                return jsonify({'success': False, 'message': str(e)}), 400

    return render_template('trial_balance_import.html', periods=periods.to_dict('records'))

@app.route('/gl-provisions', methods=['GET', 'POST'])
def gl_provisions():
    """GL Provisions"""
    periods = get_periods()

    if request.method == 'POST':
        data = request.get_json()
        period_id = data.get('period_id')
        gl_code = data.get('gl_code')
        provision_amount = float(data.get('provision_amount', 0))
        provision_type = data.get('provision_type', 'Accrual')
        description = data.get('description', '')

        if gl_code:
            add_gl_provision(int(period_id), gl_code, provision_amount, provision_type, description, 'Finance Team')
            return jsonify({'success': True, 'message': 'Provision added!'})

    return render_template('gl_provisions.html', periods=periods.to_dict('records'))

@app.route('/final-trial-balance', methods=['GET', 'POST'])
def final_trial_balance():
    """Final Trial Balance"""
    periods = get_periods()

    if request.method == 'POST':
        data = request.get_json()
        period_id = data.get('period_id')

        success = calculate_final_trial_balance(int(period_id))
        if success:
            return jsonify({'success': True, 'message': 'Calculation complete!'})

    selected_period = request.args.get('period_id')
    final_tb = None

    if selected_period:
        final_tb = get_final_trial_balance(int(selected_period))

    return render_template('final_trial_balance.html',
                         periods=periods.to_dict('records'),
                         final_tb=final_tb.to_dict('records') if final_tb is not None else None)

@app.route('/api/mis-summary/<int:period_id>')
def mis_summary_api(period_id):
    """Get MIS Summary"""
    mis_summary = get_mis_summary(period_id)
    return jsonify(mis_summary.to_dict('records'))

# ==================== PHASE 2: EXPENSE ====================

@app.route('/expense-schedule-import', methods=['GET', 'POST'])
def expense_schedule_import():
    """Import expense schedule"""
    periods = get_periods()

    if request.method == 'POST':
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'No file uploaded'}), 400

        file = request.files['file']
        period_id = request.form.get('period_id')

        if file and file.filename.endswith('.xlsx'):
            try:
                # Read all sheets to find expense data
                df = pd.read_excel(file)

                # Import expense schedule
                success = import_expense_schedule(int(period_id), df)

                if success:
                    return jsonify({'success': True, 'message': f'Expense schedule imported successfully! {len(df)} records added.'})
                else:
                    return jsonify({'success': False, 'message': 'Failed to import expenses'}), 400
            except Exception as e:
                return jsonify({'success': False, 'message': str(e)}), 400

    return render_template('expense_schedule_import.html', periods=periods.to_dict('records'))

@app.route('/expense-pivot', methods=['GET', 'POST'])
def expense_pivot():
    """Expense pivot and analysis with auto-suggestions"""
    periods = get_periods()
    period_id = request.args.get('period_id')

    pivot_data = None
    suggested_provisions = []

    if period_id:
        try:
            # Get expense pivot for selected period
            pivot_df = get_expense_pivot(int(period_id))
            if len(pivot_df) > 0:
                pivot_data = pivot_df.to_dict('records')
        except Exception as e:
            print(f"Error getting pivot: {e}")

    return render_template('expense_pivot_enhanced.html',
                         periods=periods.to_dict('records') if len(periods) > 0 else [],
                         period_id=period_id,
                         pivot_data=pivot_data,
                         suggested_provisions=suggested_provisions)

@app.route('/vendor-alignment', methods=['GET', 'POST'])
def vendor_alignment():
    """Vendor alignment and matching"""
    periods = get_periods()
    return render_template('vendor_alignment.html', periods=periods.to_dict('records'))

# ==================== PHASE 3: REPORTING ====================

@app.route('/income-statement', methods=['GET', 'POST'])
def income_statement():
    """Income statement / P&L"""
    periods = get_periods()
    return render_template('income_statement.html', periods=periods.to_dict('records'))

@app.route('/balance-sheet', methods=['GET', 'POST'])
def balance_sheet():
    """Balance sheet"""
    periods = get_periods()
    return render_template('balance_sheet.html', periods=periods.to_dict('records'))

@app.route('/financial-ratios', methods=['GET', 'POST'])
def financial_ratios():
    """Financial ratios analysis"""
    periods = get_periods()
    return render_template('financial_ratios.html', periods=periods.to_dict('records'))

@app.route('/variance-analysis', methods=['GET', 'POST'])
def variance_analysis():
    """Variance analysis"""
    periods = get_periods()
    return render_template('variance_analysis.html', periods=periods.to_dict('records'))

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('500.html'), 500

# ==================== RUN ====================

if __name__ == '__main__':
    app.run(debug=False, use_reloader=False, host='0.0.0.0', port=5000)
