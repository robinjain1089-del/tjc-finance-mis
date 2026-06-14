# TJC Finance MIS - Complete Documentation
**Build from Scratch Reference Guide**

---

## 📋 **PART 1: BUSINESS REQUIREMENTS**

### Problem Statement
TJC needs a web-based Finance Management Information System (MIS) to:
1. Import trial balance from ERP (Dynamics 365)
2. Map GL codes to MIS reporting heads
3. Add manual provisions/adjustments
4. Calculate final trial balance
5. Track detailed expenses by vendor
6. Generate financial statements (P&L, Balance Sheet, etc.)
7. Support monthly recurring workflows

### Key Users
- Finance Team (data import, provision entry)
- Management (reporting, analysis)
- Controllers (final review)

### Data Flow (High Level)
```
Excel Upload (Trial Balance) 
    ↓
GL-MIS Mapping 
    ↓
GL Provisions (manual adjustments)
    ↓
Final Trial Balance Calculation
    ↓
Financial Reports
    
Parallel: Expense Schedule (vendor-wise tracking)
    ↓
Expense Pivot Analysis
    ↓
Auto-Suggestions for Missing Expenses
```

---

## 🏗️ **PART 2: SYSTEM ARCHITECTURE**

### Technology Stack
- **Backend:** Flask (Python web framework)
- **Frontend:** Bootstrap 5.3 (CSS framework)
- **Database:** SQLite (local file-based, zero licensing cost)
- **Data Processing:** Pandas (Excel import/manipulation)
- **Styling:** Vibrant gradient colors (pink, purple, cyan, orange, green)

### Three-Layer Architecture
```
┌─────────────────────────────────────┐
│    User Interface (Flask Templates) │
│    ├─ Dashboard
│    ├─ Period Management
│    ├─ GL-MIS Mapping
│    ├─ Trial Balance Import
│    ├─ GL Provisions
│    ├─ Expense Schedule
│    └─ Financial Reports
└─────────────────────────────────────┘
            ↕ HTTP
┌─────────────────────────────────────┐
│    Business Logic Layer (Flask)     │
│    ├─ Routes (app_bootstrap.py)
│    ├─ Request handling
│    └─ Response formatting
└─────────────────────────────────────┘
            ↕ SQL
┌─────────────────────────────────────┐
│    Data Layer (database.py)         │
│    ├─ Database operations
│    ├─ CRUD functions
│    └─ Data validation
└─────────────────────────────────────┘
            ↕ File I/O
┌─────────────────────────────────────┐
│    Storage (tjc_finance_mis.db)     │
│    └─ SQLite Database
└─────────────────────────────────────┘
```

---

## 💾 **PART 3: DATABASE SCHEMA**

### Database File
- **Name:** `tjc_finance_mis.db`
- **Type:** SQLite (single file, portable, zero setup)
- **Location:** Same folder as `app_bootstrap.py`

### Table Structure

#### 1. **periods** (Financial periods/months)
```
period_id (INTEGER, PRIMARY KEY)
period_name (TEXT, UNIQUE) - e.g., "2026-03", "March 2026"
period_date (DATE) - End date of period
created_at (TIMESTAMP) - Auto-generated
```

#### 2. **gl_mis_mapping** (GL Code to MIS Head mapping)
```
mapping_id (INTEGER, PRIMARY KEY)
gl_code (TEXT, UNIQUE) - e.g., "5101"
gl_name (TEXT) - e.g., "Office Supplies"
mis_head (TEXT) - e.g., "Overhead", "Revenue", "Cost of Goods"
mis_category (TEXT) - Optional sub-category
created_at (TIMESTAMP)
```

#### 3. **trial_balance_raw** (Raw imported data from ERP)
```
tb_id (INTEGER, PRIMARY KEY)
period_id (INTEGER, FK) → periods.period_id
gl_code (TEXT)
gl_name (TEXT)
opening_balance (REAL)
debit (REAL)
credit (REAL)
closing_balance (REAL)
created_at (TIMESTAMP)
```

#### 4. **gl_provisions** (Manual GL-level adjustments)
```
prov_id (INTEGER, PRIMARY KEY)
period_id (INTEGER, FK) → periods.period_id
gl_code (TEXT)
provision_amount (REAL)
provision_type (TEXT) - "Accrual", "Reserve", "Depreciation", etc.
description (TEXT)
created_by (TEXT)
created_at (TIMESTAMP)
```

#### 5. **trial_balance_final** (GL + Provisions + MIS mapping)
```
final_tb_id (INTEGER, PRIMARY KEY)
period_id (INTEGER, FK) → periods.period_id
gl_code (TEXT)
gl_name (TEXT)
mis_head (TEXT) - From mapping
raw_closing_balance (REAL)
provision_amount (REAL)
final_closing_balance (REAL) = raw + provision
created_at (TIMESTAMP)
```

#### 6. **expense_schedule** (Detailed vendor-wise expenses)
```
exp_id (INTEGER, PRIMARY KEY)
period_id (INTEGER, FK) → periods.period_id
gl_code (TEXT)
account_name (TEXT)
vendor_name (TEXT)
expense_amount (REAL)
description (TEXT)
created_at (TIMESTAMP)
```

#### 7. **expense_provisions** (Vendor-level provisions/adjustments)
```
exp_prov_id (INTEGER, PRIMARY KEY)
period_id (INTEGER, FK) → periods.period_id
gl_code (TEXT)
account_name (TEXT)
vendor_name (TEXT)
provision_amount (REAL)
provision_reason (TEXT)
created_by (TEXT)
created_at (TIMESTAMP)
```

#### 8. **users** (Multi-user tracking)
```
user_id (INTEGER, PRIMARY KEY)
username (TEXT, UNIQUE)
email (TEXT)
role (TEXT) - "Finance", "Manager", "Controller"
created_at (TIMESTAMP)
```

---

## 📁 **PART 4: PROJECT FILE STRUCTURE**

```
tjc_finance_mis/
├── app_bootstrap.py              # Main Flask application
├── database.py                   # Database layer (all DB operations)
├── tjc_finance_mis.db            # SQLite database (auto-created)
├── templates/
│   ├── base.html                 # Base layout with navbar/sidebar
│   ├── dashboard.html
│   ├── period_management.html
│   ├── gl_mis_mapping.html
│   ├── trial_balance_import.html
│   ├── gl_provisions.html
│   ├── final_trial_balance.html
│   ├── expense_schedule_import.html
│   ├── expense_pivot_enhanced.html
│   ├── vendor_alignment.html
│   ├── income_statement.html
│   ├── balance_sheet.html
│   ├── financial_ratios.html
│   ├── variance_analysis.html
│   ├── 404.html                  # Error pages
│   └── 500.html
└── static/
    └── (Bootstrap CSS is from CDN, no local files needed)
```

---

## 🔧 **PART 5: CORE CODE FILES**

### File 1: `database.py` - Database Layer

**Purpose:** All database operations and business logic

**Key Functions:**

```python
# Initialization
init_database()  # Create all tables

# Period Management
add_period(period_name, period_date) → period_id
get_periods() → DataFrame with all periods

# GL-MIS Mapping
add_gl_mis_mapping(gl_code, gl_name, mis_head, mis_category)
get_gl_mis_mapping() → DataFrame

# Trial Balance Import
import_trial_balance(period_id, df_tb) → bool
  # Reads Excel columns: GL Code, GL Name, Opening Balance, Debit, Credit, Closing Balance
  # Handles variations: 'GL Code' or 'gl_code' or 'Ledger account'

# GL Provisions
add_gl_provision(period_id, gl_code, provision_amount, provision_type, description, created_by)
calculate_final_trial_balance(period_id) → bool
  # Joins: trial_balance_raw + gl_provisions + gl_mis_mapping
  # Formula: final_balance = raw_closing_balance + provision_amount

# Trial Balance Retrieval
get_final_trial_balance(period_id) → DataFrame
get_mis_summary(period_id) → DataFrame (grouped by MIS head)

# Expense Management
import_expense_schedule(period_id, df_expenses) → bool
  # Reads Excel columns: GL Code/Ledger account, Account Name, Vendor Name, Amount, Description
  # Handles: 'Ledger account' as alternative to 'GL Code'

get_expense_pivot(period_id, gl_code=None) → DataFrame
  # Returns: vendor_name, account_name, gl_code, total_amount (grouped by vendor)

add_expense_provision(period_id, gl_code, account_name, vendor_name, provision_amount, reason, created_by)
get_expense_provisions(period_id) → DataFrame

# Financial Summary (for reports)
get_financial_summary(period_id) → DataFrame
```

**Key Design Patterns:**
- All functions return DataFrames (pandas) for easy manipulation
- Database connection opened/closed in each function (stateless)
- Exception handling with logging to terminal
- Support for column name variations (gl_code, GL Code, Ledger account, etc.)

---

### File 2: `app_bootstrap.py` - Flask Application

**Purpose:** Web server and route handlers

**Structure:**
```python
# Imports
from flask import Flask, render_template, request, jsonify
import pandas as pd
from database import *  # All DB functions

# Initialize
app = Flask(__name__)
app.secret_key = 'tjc_finance_mis_secret_key_2026'
init_database()  # Initialize DB on startup

# PHASE 1: CORE ROUTES
@app.route('/')  # Dashboard
@app.route('/period-management')  # Create periods
@app.route('/gl-mis-mapping')  # Map GL codes
@app.route('/trial-balance-import')  # Upload TB Excel
@app.route('/gl-provisions')  # Add provisions
@app.route('/final-trial-balance')  # Calculate & view final TB

# PHASE 2: EXPENSE ROUTES
@app.route('/expense-schedule-import')  # Upload expense Excel
@app.route('/expense-pivot')  # View expense pivot
@app.route('/vendor-alignment')  # Match vendors

# PHASE 3: REPORTING ROUTES
@app.route('/income-statement')  # P&L
@app.route('/balance-sheet')
@app.route('/financial-ratios')
@app.route('/variance-analysis')

# ERROR HANDLERS
@app.errorhandler(404)
@app.errorhandler(500)

# RUN
if __name__ == '__main__':
    app.run(debug=False, use_reloader=False, host='0.0.0.0', port=5000)
```

**Important Route Details:**

#### Trial Balance Import
```python
POST /trial-balance-import
Input: 
  - period_id (form)
  - file (Excel, sheet: 'TB-UK')
Output: { success: bool, message: string, record_count: int }
```

#### Expense Schedule Import
```python
POST /expense-schedule-import
Input: 
  - period_id (form)
  - file (Excel, columns: Ledger account, Account name, Vendor name, Amount, Description)
Output: { success: bool, message: string, record_count: int }
```

---

### File 3: `base.html` - Master Template

**Features:**
- Navigation bar with vibrant gradient (pink→purple→cyan→orange)
- Sidebar with collapsible sections (Phase 1, 2, 3)
- Bootstrap 5.3 responsive design
- Color scheme:
  - Primary: #ff006e (bright pink)
  - Accent colors: #9d4edd (purple), #0099ff (cyan), #00d4ff, #ff3a70, #00f5ff, #ffbe0b

**Blocks:**
```html
{% block title %}Page Title{% endblock %}
{% block content %}Page Content{% endblock %}
```

**Navigation Structure:**
```
TJC Finance MIS (Logo)
├─ PHASE 1: CORE
│  ├─ Dashboard
│  ├─ Period Management
│  ├─ GL-MIS Mapping
│  ├─ Trial Balance Import
│  ├─ GL Provisions
│  └─ Final Trial Balance
├─ PHASE 2: EXPENSE
│  ├─ Expense Import
│  ├─ Expense Pivot
│  └─ Vendor Match
└─ PHASE 3: REPORTING
   ├─ Income Statement
   ├─ Balance Sheet
   ├─ Financial Ratios
   └─ Variance Analysis
```

---

## 🔄 **PART 6: COMPLETE WORKFLOW**

### Month-End Workflow (Step by Step)

#### **Step 1: Period Setup**
```
URL: http://localhost:5000/period-management
1. Click "Create New Period"
2. Enter Period Name: "2026-03" (or "March 2026")
3. Enter Period Date: 31/03/2026
4. Click "✓ Create Period"
Result: New period created in database
```

#### **Step 2: GL-MIS Mapping** (One-time setup)
```
URL: http://localhost:5000/gl-mis-mapping
1. Click "Add Mapping"
2. GL Code: "5101"
3. GL Name: "Office Supplies"
4. MIS Head: "Operating Expenses"
5. MIS Category: "Overhead"
6. Click "Add"
Result: Mapping saved for P&L generation
```

#### **Step 3: Import Trial Balance**
```
URL: http://localhost:5000/trial-balance-import
1. Select Period: "2026-03"
2. Upload Excel file (Sheet: 'TB-UK')
   Columns needed:
   - GL Code
   - GL Name
   - Opening Balance
   - Debit
   - Credit
   - Closing Balance
3. Click Upload
Result: Raw trial balance stored in database
Success message: "✓ 250 GL accounts imported!"
```

#### **Step 4: Add GL Provisions** (if needed)
```
URL: http://localhost:5000/gl-provisions
1. Select Period
2. Enter GL Code: "5102"
3. Enter Provision Amount: 10000
4. Select Type: "Accrual"
5. Enter Description: "Unpaid utilities"
6. Click Add
Result: Adjustment stored
```

#### **Step 5: Calculate Final Trial Balance**
```
URL: http://localhost:5000/final-trial-balance
1. Select Period: "2026-03"
2. Click "Calculate Final TB"
   (Automatically joins: TB Raw + GL Provisions + GL-MIS Mapping)
3. Click "Generate PDF" (optional)
Result: Final TB with provisions shown, MIS heads assigned
```

#### **Step 6: Import Expense Schedule**
```
URL: http://localhost:5000/expense-schedule-import
1. Select Period: "2026-03"
2. Upload Excel file
   Columns:
   - Ledger account (or GL Code)
   - Account name
   - Vendor name
   - Amount
   - Description
3. Click Upload
Result: "✓ Successfully imported 14226 expense records"
```

#### **Step 7: Review Expense Pivot**
```
URL: http://localhost:5000/expense-pivot
1. Click Period Button: "📅 2026-03"
2. System displays:
   GL Code | Account Name | Vendor Name | Amount
   5101    | Office Supp  | ABC Supplies | 2,500.00
   5102    | Utilities    | City Power   | 15,000.00
Result: Vendor-wise expense breakdown visible
```

#### **Step 8: Generate Financial Reports**
```
URL: http://localhost:5000/income-statement
1. Select Period: "2026-03"
2. Click "Generate P&L"
Result: P&L statement with revenue, COGS, gross profit, operating income, net income

Similar for:
- /balance-sheet (Assets, Liabilities, Equity)
- /financial-ratios (Profitability, Liquidity, Leverage)
- /variance-analysis (Actual vs Budget comparisons)
```

---

## ⚙️ **PART 7: CRITICAL IMPLEMENTATION DETAILS**

### Column Name Flexibility (IMPORTANT!)
The import functions support MULTIPLE column name variations:

**Trial Balance:**
- GL Code, gl_code, Ledger account (they're all accepted)
- Opening Balance, opening_balance
- Debit, debit, etc.

**Expense Schedule:**
- Ledger account, GL Code, gl_code
- Account Name, account_name, Account name
- Vendor Name, vendor_name, Vendor name
- Amount, expense_amount
- Description, description

**Why?** Different Excel exports use different naming conventions. The system is flexible.

### Data Type Handling
```python
# All amount fields converted to float
float(row.get('Amount', 0) or 0)

# All text fields stripped of whitespace
str(row.get('Vendor Name', '')).strip()

# Currency formatting in display (not storage)
# Display: $2,500.00
# Storage: 2500.0
```

### Error Handling Pattern
```python
try:
    # Database operation
    conn.commit()
    return True
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()  # Full stack trace
    return False
```

---

## 🎨 **PART 8: UI/UX DESIGN STANDARDS**

### Color Palette
```
Primary Pink:     #ff006e
Light Pink:       #ff3a70
Purple:           #9d4edd
Cyan:             #0099ff
Light Cyan:       #00d4ff
Orange:           #ffbe0b
Green:            #10b981

Gradients:
Navbar: linear-gradient(90deg, #ff006e 0%, #ff3a70 25%, #9d4edd 50%, #0099ff 75%, #00d4ff 100%)
Cards: Solid colors with hover effects
```

### Component Styling
- **Buttons:** Vibrant colors, rounded corners
- **Tables:** Striped rows, alternating colors
- **Cards:** Soft shadows, white background
- **Forms:** Clean inputs, validation feedback
- **Alerts:** Color-coded (success=green, error=red, info=blue)

### Responsive Design
```
Desktop: Full layout, sidebars visible
Tablet:  Collapsed sidebar, single column
Mobile:  Stack all elements vertically
```

---

## 🚀 **PART 9: SETUP & DEPLOYMENT**

### Prerequisites
```
Python 3.7+
pip (Python package manager)
```

### Installation Steps
```bash
# 1. Install dependencies
pip install flask pandas openpyxl --break-system-packages

# 2. Navigate to project folder
cd "C:\Users\robin.jain\OneDrive - Vaibhav Global Limited\Documents\Claude\Projects\TJC Finance MIS\tjc_finance_mis"

# 3. Initialize database
python database.py

# 4. Start Flask server
python app_bootstrap.py

# 5. Open browser
# Navigate to: http://localhost:5000
```

### Important Configuration
```python
# app_bootstrap.py Line 253:
app.run(
    debug=False,              # No debug mode (stable)
    use_reloader=False,       # No auto-reload (prevents crashes)
    host='0.0.0.0',          # Accessible from any network
    port=5000                # Fixed port
)
```

---

## ❌ **PART 10: KNOWN ISSUES & FIXES**

### Issue 1: Flask Watchdog Continuous Restart
**Problem:** Flask keeps restarting in debug mode
**Fix:** Use `debug=False, use_reloader=False`

### Issue 2: Path with Spaces Breaking Commands
**Problem:** Folder path has spaces, cmd breaks
**Fix:** Always use quotes: `cd "path with spaces"`

### Issue 3: Template Files Not Found
**Problem:** 404.html, 500.html missing
**Fix:** Create both error template files

### Issue 4: Expense Data Not Importing
**Problem:** Column names don't match (GL Code vs Ledger account)
**Fix:** Updated import_expense_schedule() to accept multiple column name variations

### Issue 5: Dropdown Selection Not Working
**Problem:** HTML dropdown closing without selection
**Fix:** Changed to period buttons instead of dropdown

### Issue 6: Data Not Persisting
**Problem:** User worried data gets deleted
**Fix:** SQLite stores data permanently in tjc_finance_mis.db file

---

## 📊 **PART 11: DATA FLOW DIAGRAMS**

### Trial Balance Processing
```
Excel File (TB-UK sheet)
    ↓ [import_trial_balance()]
    ↓ Parse: GL Code, GL Name, Closing Balance
    ↓ Store in: trial_balance_raw table
    ↓
GL-MIS Mapping (lookup)
    ↓
GL Provisions (manual adjustments)
    ↓ [calculate_final_trial_balance()]
    ↓ Formula: raw_closing + provision
    ↓ Store in: trial_balance_final table
    ↓
Reports (P&L, Balance Sheet, etc.)
```

### Expense Processing
```
Excel File (Expenses Schedule)
    ↓ [import_expense_schedule()]
    ↓ Parse: GL Code, Account Name, Vendor Name, Amount
    ↓ Store in: expense_schedule table
    ↓
Expense Pivot [get_expense_pivot()]
    ↓ GROUP BY: vendor_name, account_name, gl_code
    ↓ SUM: expense_amount
    ↓
Display in: Expense Pivot page (vendor-wise breakdown)
```

---

## 🔐 **PART 12: DATA SECURITY & VALIDATION**

### Input Validation
```python
# All numeric inputs validated
try:
    amount = float(amount_input)
except:
    return error("Invalid amount")

# All text inputs sanitized
gl_code = str(gl_code).strip()

# Database uses parameterized queries (SQL injection prevention)
cursor.execute('SELECT * FROM periods WHERE period_id = ?', (period_id,))
```

### Database Integrity
```
Foreign Keys:
- trial_balance_raw.period_id → periods.period_id
- gl_provisions.period_id → periods.period_id
- trial_balance_final.period_id → periods.period_id
- expense_schedule.period_id → periods.period_id

Unique Constraints:
- periods.period_name (no duplicate months)
- gl_mis_mapping.gl_code (one mapping per GL)
```

---

## 📈 **PART 13: FUTURE ENHANCEMENTS**

### Phase 4: Advanced Analysis
- Cash flow statement
- Budget vs Actual analysis
- Variance trend analysis (period-over-period)
- Department-wise P&L

### Phase 5: Automation
- Auto-import from Dynamics 365 API
- Auto-email reports monthly
- Scheduled data exports

### Phase 6: Collaboration
- User roles (Admin, Manager, Viewer)
- Approval workflows
- Audit trail of changes

### Phase 7: Mobile
- Mobile app for expense entry
- Real-time notifications
- Offline mode with sync

---

## 🎯 **SUMMARY: QUICK REFERENCE**

### To Start Fresh:
1. Create `tjc_finance_mis/` folder
2. Create 3 files: `app_bootstrap.py`, `database.py`, `templates/base.html`
3. Copy all code from this document
4. Create HTML templates folder
5. Run `python database.py` (creates database)
6. Run `python app_bootstrap.py` (starts server)
7. Open `http://localhost:5000`

### File Count
- Python files: 2 (app_bootstrap.py, database.py)
- HTML templates: 15
- Database: 1 (auto-created: tjc_finance_mis.db)
- CSS: 0 (Bootstrap from CDN)

### Key Concepts
- **Three-layer architecture** (UI → Business Logic → Database)
- **Monthly workflows** (Period → Import TB → Import Expenses → Reports)
- **Data persistence** (SQLite = single file, no setup needed)
- **Flexibility** (Accepts multiple column name formats)
- **Professional UI** (Bootstrap + vibrant colors)

---

**This documentation is the complete blueprint for TJC Finance MIS. Use it to rebuild the system clean and error-free!**
