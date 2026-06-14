from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.utils import secure_filename
import pandas as pd
import os
from datetime import datetime, timedelta
from functools import wraps
import io

from database import TJCFinanceDB

# ============================================================================
# TJC FINANCE MIS - FLASK APPLICATION
# Multi-user Finance Application with Login
# ============================================================================

app = Flask(__name__)
app.secret_key = 'tjc-finance-mis-secret-key-change-in-production'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload
app.config['UPLOAD_FOLDER'] = 'temp_uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize database
db = TJCFinanceDB()

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current logged-in user"""
    if 'user_id' in session:
        return db.get_user(session['user_id'])
    return None

def allowed_file(filename):
    """Check if file extension is allowed"""
    allowed_extensions = {'xlsx', 'xls', 'csv'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = db.verify_user(username, password)

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid username or password')

    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('login'))

# ============================================================================
# MAIN ROUTES
# ============================================================================

@app.route('/')
def index():
    """Home page - redirect to dashboard if logged in"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    user = get_current_user()
    periods = db.get_periods()

    return render_template('dashboard.html',
                         user=user,
                         periods=periods)

# ============================================================================
# PERIOD MANAGEMENT
# ============================================================================

@app.route('/period/create', methods=['POST'])
@login_required
def create_period():
    """Create new period"""
    user = get_current_user()
    data = request.get_json()

    period_name = data.get('period_name')
    year = data.get('year')
    month = data.get('month')

    if db.create_period(period_name, year, month):
        return jsonify({'success': True, 'message': 'Period created successfully'})
    else:
        return jsonify({'success': False, 'message': 'Period already exists'}), 400

@app.route('/period/<int:period_id>')
@login_required
def period_detail(period_id):
    """Period detail page"""
    user = get_current_user()
    period = db.get_period(period_id)
    stats = db.get_dashboard_stats(period_id)

    if not period:
        return redirect(url_for('dashboard'))

    return render_template('period_detail.html',
                         user=user,
                         period=period,
                         stats=stats)

# ============================================================================
# GL MAPPING
# ============================================================================

@app.route('/gl-mapping')
@login_required
def gl_mapping():
    """GL Mapping page"""
    user = get_current_user()
    mappings = db.get_gl_mappings()

    return render_template('gl_mapping.html',
                         user=user,
                         mappings=mappings)

@app.route('/gl-mapping/add', methods=['POST'])
@login_required
def add_gl_mapping():
    """Add single GL mapping"""
    user = get_current_user()
    data = request.get_json()

    db.add_gl_mapping(
        gl_code=data.get('gl_code'),
        gl_description=data.get('gl_description'),
        mis_category=data.get('mis_category'),
        mis_subcategory=data.get('mis_subcategory'),
        created_by=user['username']
    )

    return jsonify({'success': True, 'message': 'GL mapping added successfully'})

@app.route('/gl-mapping/bulk-upload', methods=['POST'])
@login_required
def bulk_upload_gl_mapping():
    """Bulk upload GL mapping"""
    user = get_current_user()

    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file provided'}), 400

    file = request.files['file']

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Invalid file format'}), 400

    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        db.bulk_import_gl_mapping(df, user['username'])

        return jsonify({'success': True, 'message': f'Imported {len(df)} GL mappings'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

# ============================================================================
# TRIAL BALANCE IMPORT
# ============================================================================

@app.route('/period/<int:period_id>/trial-balance')
@login_required
def trial_balance_import(period_id):
    """Trial balance import page"""
    user = get_current_user()
    period = db.get_period(period_id)
    tb_data = db.get_trial_balance_raw(period_id)

    if not period:
        return redirect(url_for('dashboard'))

    return render_template('trial_balance_import.html',
                         user=user,
                         period=period,
                         tb_data=tb_data)

@app.route('/period/<int:period_id>/trial-balance/upload', methods=['POST'])
@login_required
def upload_trial_balance(period_id):
    """Upload trial balance"""
    user = get_current_user()
    period = db.get_period(period_id)

    if not period:
        return jsonify({'success': False, 'message': 'Period not found'}), 404

    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file provided'}), 400

    file = request.files['file']

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Invalid file format'}), 400

    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        # Handle column name variations
        col_mapping = {
            'GL Code': ['GL Code', 'gl_code', 'GL_CODE'],
            'GL Description': ['GL Description', 'gl_description', 'GL_DESCRIPTION'],
            'Opening Balance': ['Opening Balance', 'opening_balance', 'OPENING_BALANCE'],
            'Debits': ['Debits', 'debits', 'DEBITS'],
            'Credits': ['Credits', 'credits', 'CREDITS'],
            'Closing Balance': ['Closing Balance', 'closing_balance', 'CLOSING_BALANCE']
        }

        # Rename columns
        for standard_col, alternatives in col_mapping.items():
            for alt in alternatives:
                if alt in df.columns:
                    df.rename(columns={alt: standard_col}, inplace=True)
                    break

        db.import_trial_balance(period_id, df, user['username'])

        return jsonify({'success': True, 'message': f'Imported {len(df)} records'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/period/<int:period_id>/trial-balance/data')
@login_required
def get_trial_balance_data(period_id):
    """Get trial balance data as JSON"""
    tb_data = db.get_trial_balance_raw(period_id)
    return jsonify(tb_data)

# ============================================================================
# EXPENSE SCHEDULE
# ============================================================================

@app.route('/period/<int:period_id>/expense-schedule')
@login_required
def expense_schedule(period_id):
    """Expense schedule page"""
    user = get_current_user()
    period = db.get_period(period_id)
    exp_data = db.get_expense_schedule(period_id)
    pivot_data = db.get_expense_pivot(period_id)

    if not period:
        return redirect(url_for('dashboard'))

    return render_template('expense_schedule.html',
                         user=user,
                         period=period,
                         exp_data=exp_data,
                         pivot_data=pivot_data)

@app.route('/period/<int:period_id>/expense-schedule/upload', methods=['POST'])
@login_required
def upload_expense_schedule(period_id):
    """Upload expense schedule"""
    user = get_current_user()
    period = db.get_period(period_id)

    if not period:
        return jsonify({'success': False, 'message': 'Period not found'}), 404

    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file provided'}), 400

    file = request.files['file']

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Invalid file format'}), 400

    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        db.import_expense_schedule(period_id, df, user['username'])

        return jsonify({'success': True, 'message': f'Imported {len(df)} records'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/period/<int:period_id>/expense-schedule/pivot')
@login_required
def get_expense_pivot(period_id):
    """Get expense pivot data"""
    pivot = db.get_expense_pivot(period_id)
    return jsonify(pivot)

# ============================================================================
# EXPENSE PROVISIONS (VENDOR ACCRUALS)
# ============================================================================

@app.route('/period/<int:period_id>/expense-provisions')
@login_required
def expense_provisions(period_id):
    """Expense provisions page"""
    user = get_current_user()
    period = db.get_period(period_id)
    provisions = db.get_expense_provisions(period_id)
    pivot = db.get_expense_pivot(period_id)

    if not period:
        return redirect(url_for('dashboard'))

    return render_template('expense_provisions.html',
                         user=user,
                         period=period,
                         provisions=provisions,
                         pivot=pivot)

@app.route('/period/<int:period_id>/expense-provisions/create', methods=['POST'])
@login_required
def create_expense_provision(period_id):
    """Create expense provision"""
    user = get_current_user()
    data = request.get_json()

    provision_id = db.create_expense_provision(
        period_id=period_id,
        vendor_name=data.get('vendor_name'),
        vendor_code=data.get('vendor_code'),
        gl_code=data.get('gl_code'),
        account_name=data.get('account_name'),
        description=data.get('description'),
        current_amount=float(data.get('current_amount', 0)),
        created_by=user['username']
    )

    # Get the created provision to return details
    provisions = db.get_expense_provisions(period_id)
    provision = next((p for p in provisions if p['id'] == provision_id), None)

    return jsonify({
        'success': True,
        'message': 'Provision created successfully',
        'provision': dict(provision) if provision else None
    })

@app.route('/period/<int:period_id>/expense-provisions/<int:prov_id>/update', methods=['POST'])
@login_required
def update_expense_provision(period_id, prov_id):
    """Update expense provision"""
    user = get_current_user()
    data = request.get_json()

    accrued_amount = float(data.get('accrued_amount', 0))
    status = data.get('status', 'pending')

    db.update_expense_provision(prov_id, accrued_amount, status)

    return jsonify({'success': True, 'message': 'Provision updated successfully'})

# ============================================================================
# MANUAL PROVISIONS (ADJUSTMENTS)
# ============================================================================

@app.route('/period/<int:period_id>/manual-provisions')
@login_required
def manual_provisions(period_id):
    """Manual provisions page"""
    user = get_current_user()
    period = db.get_period(period_id)
    provisions = db.get_manual_provisions(period_id)
    mappings = db.get_gl_mappings()

    if not period:
        return redirect(url_for('dashboard'))

    return render_template('manual_provisions.html',
                         user=user,
                         period=period,
                         provisions=provisions,
                         mappings=mappings)

@app.route('/period/<int:period_id>/manual-provisions/create', methods=['POST'])
@login_required
def create_manual_provision(period_id):
    """Create manual provision"""
    user = get_current_user()
    data = request.get_json()

    provision_id = db.create_manual_provision(
        period_id=period_id,
        provision_type=data.get('provision_type'),
        description=data.get('description'),
        debit_gl_code=data.get('debit_gl_code'),
        debit_account=data.get('debit_account'),
        debit_amount=float(data.get('debit_amount', 0)),
        credit_gl_code=data.get('credit_gl_code'),
        credit_account=data.get('credit_account'),
        created_by=user['username']
    )

    return jsonify({
        'success': True,
        'message': 'Manual provision created successfully',
        'provision_id': provision_id
    })

@app.route('/period/<int:period_id>/manual-provisions/<int:prov_id>/update', methods=['POST'])
@login_required
def update_manual_provision(period_id, prov_id):
    """Update manual provision"""
    user = get_current_user()
    data = request.get_json()

    description = data.get('description')
    debit_amount = float(data.get('debit_amount', 0))

    db.update_manual_provision(prov_id, description, debit_amount)

    return jsonify({'success': True, 'message': 'Provision updated successfully'})

@app.route('/period/<int:period_id>/manual-provisions/<int:prov_id>/delete', methods=['POST'])
@login_required
def delete_manual_provision(period_id, prov_id):
    """Delete manual provision"""
    user = get_current_user()

    db.delete_manual_provision(prov_id)

    return jsonify({'success': True, 'message': 'Provision deleted successfully'})

# ============================================================================
# FINAL TRIAL BALANCE
# ============================================================================

@app.route('/period/<int:period_id>/final-trial-balance')
@login_required
def final_trial_balance(period_id):
    """Final trial balance page"""
    user = get_current_user()
    period = db.get_period(period_id)

    if not period:
        return redirect(url_for('dashboard'))

    # Calculate final trial balance
    db.calculate_final_trial_balance(period_id, user['id'])

    final_tb = db.get_final_trial_balance(period_id)

    return render_template('final_trial_balance.html',
                         user=user,
                         period=period,
                         final_tb=final_tb)

@app.route('/period/<int:period_id>/final-trial-balance/data')
@login_required
def get_final_trial_balance_data(period_id):
    """Get final trial balance as JSON"""
    final_tb = db.get_final_trial_balance(period_id)
    return jsonify(final_tb)

# ========== ADVANCED FEATURES - EXPENSE ANALYSIS & AI ==========

@app.route('/period/<int:period_id>/expense-analysis')
@login_required
def expense_analysis(period_id):
    """Expense analysis with AI suggestions"""
    user = get_current_user()
    period = db.get_period(period_id)

    # Get AI-suggested provisions
    provisions = db.generate_ai_provisions_batch(period_id, user['username'])

    return render_template('expense_analysis.html',
                         user=user,
                         period=period,
                         provisions=provisions)

@app.route('/period/<int:period_id>/approve-provisions', methods=['POST'])
@login_required
def approve_provisions(period_id):
    """Approve AI-suggested provisions"""
    user = get_current_user()
    data = request.json

    # Process approved provisions
    for prov in data.get('provisions', []):
        if prov.get('approved'):
            db.create_expense_provision(
                period_id=period_id,
                vendor_name=prov['vendor_name'],
                gl_code=prov['gl_code'],
                account_name=prov['account_name'],
                current_amount=prov['current_amount'],
                suggested_amount=prov['suggested_amount'],
                accrued_amount=prov['suggested_amount'],
                created_by=user['username']
            )

    return jsonify({'status': 'success'})

# ========== FINANCIAL STATEMENTS ==========

@app.route('/period/<int:period_id>/balance-sheet')
@login_required
def balance_sheet(period_id):
    """Generate and display Balance Sheet"""
    user = get_current_user()
    period = db.get_period(period_id)

    # Generate Balance Sheet
    bs_data = db.generate_balance_sheet(period_id)

    return render_template('financial_statements/balance_sheet.html',
                         user=user,
                         period=period,
                         bs_data=bs_data)

@app.route('/period/<int:period_id>/profit-loss')
@login_required
def profit_loss(period_id):
    """Generate and display P&L Statement"""
    user = get_current_user()
    period = db.get_period(period_id)

    # Generate P&L
    pl_data = db.generate_profit_loss(period_id)

    return render_template('financial_statements/profit_loss.html',
                         user=user,
                         period=period,
                         pl_data=pl_data)

@app.route('/period/<int:period_id>/cash-flow')
@login_required
def cash_flow(period_id):
    """Generate and display Cash Flow Statement"""
    user = get_current_user()
    period = db.get_period(period_id)

    # Generate Cash Flow
    cf_data = db.generate_cash_flow(period_id)

    return render_template('financial_statements/cash_flow.html',
                         user=user,
                         period=period,
                         cf_data=cf_data)

@app.route('/period/<int:period_id>/financial-dashboard')
@login_required
def financial_dashboard(period_id):
    """Consolidated financial dashboard"""
    user = get_current_user()
    period = db.get_period(period_id)

    # Generate all statements
    bs_data = db.generate_balance_sheet(period_id)
    pl_data = db.generate_profit_loss(period_id)
    cf_data = db.generate_cash_flow(period_id)

    return render_template('financial_statements/dashboard.html',
                         user=user,
                         period=period,
                         bs_data=bs_data,
                         pl_data=pl_data,
                         cf_data=cf_data)

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    return render_template('500.html'), 500

# ============================================================================
# RUN APPLICATION
# ============================================================================

if __name__ == '__main__':
    print("=" * 80)
    print("TJC FINANCE MIS - Starting Application")
    print("=" * 80)
    print("\n✅ Database initialized")
    print(f"📍 Database path: {db.db_path}")
    print("\n🌐 Application starting on http://0.0.0.0:5000")
    print("\n📝 Login credentials:")
    print("   Username: admin")
    print("   Password: admin123")
    print("\n⚠️  IMPORTANT: Change password after first login!")
    print("\n" + "=" * 80)

    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )
