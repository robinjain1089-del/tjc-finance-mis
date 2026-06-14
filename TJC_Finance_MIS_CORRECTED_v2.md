# TJC Finance MIS - CORRECTED SPECIFICATION v2.0
**Updated with Actual Requirements**

---

## 🔄 **KEY CORRECTIONS FROM v1.0**

### 1. GL Mapping is OPTIONAL, Not Mandatory
- ❌ OLD: GL Mapping required before Trial Balance
- ✅ NEW: GL Mapping can be done anytime (Phase 1 or later)
- ✅ NEW: Bulk upload capability for GL Mapping sheet

### 2. GL Provisions = Actual Journal Entries
- ❌ OLD: Single line provisions (just adjustment amount)
- ✅ NEW: Dual-entry (Debit column + Credit column)
- ✅ NEW: Two types:
  - **Vendor Accruals:** Vendor Expense → Accrued Liability
  - **Manual JVs:** Any account to any account

### 3. Monthly Aging of Payables
- ✅ NEW: GL Provisions shown with columns for each month
- ✅ NEW: Previous month entries visible (not deleted)
- ✅ NEW: Running balance of unpaid vendors

### 4. GL Provisions Structure
Instead of:
```
Period | GL Code | Amount | Type
```

New structure:
```
Vendor/Account | Account Code | Description | Jun-2026 | Jul-2026 | Aug-2026 | Notes
ABC Supplies   | 5101/2101    | Office Supp  | 2500     | -2500    | 0        | Paid in July
City Power     | 5102/2101    | Utilities    | 15000    | 15000    | 0        | Still pending
```

Where: Debit (positive) | Credit (negative) for each month

---

## 🏗️ **UPDATED SYSTEM ARCHITECTURE**

### Revised Data Flow
```
Step 1: Import Trial Balance (Mandatory)
   └─ Excel upload (Sheet: TB-UK)
      └─ Columns: GL Code, GL Name, Opening, Debit, Credit, Closing

Step 2: [OPTIONAL] GL Mapping (Can do later)
   ├─ Option A: Single entry form
   └─ Option B: Bulk upload Excel sheet
      └─ Columns: GL Code, GL Name, MIS Head, Category

Step 3: Import Expense Schedule (Mandatory)
   └─ Excel upload
      └─ Columns: Ledger account, Account name, Vendor name, Amount, Description

Step 4: GL Provisions Entry (Like Journal Entries)
   ├─ Vendor Accruals (Debit/Credit pairs)
   │  └─ DR: Vendor Expense Account → CR: Accrued Liability (2101)
   ├─ Manual JV Entries
   │  └─ Any DR account → Any CR account
   └─ Monthly tracking (add new column each month)

Step 5: Calculate Final Trial Balance (Only if GL Mapping exists)
   └─ Formula: Raw TB + GL Provisions + MIS Mapping

Step 6: Financial Reports (Only if GL Mapping exists)
   └─ P&L, Balance Sheet, etc.

Step 7: Expense Pivot Analysis (Always available)
   └─ Vendor-wise expense breakdown (no mapping needed)
```

---

## 💾 **UPDATED DATABASE SCHEMA**

### New/Modified Tables

#### 1. **periods** (UNCHANGED)
```
period_id, period_name, period_date, created_at
```

#### 2. **gl_mis_mapping** (UNCHANGED, but optional)
```
mapping_id, gl_code, gl_name, mis_head, mis_category, created_at
Note: No longer mandatory for system to work
```

#### 3. **trial_balance_raw** (UNCHANGED)
```
tb_id, period_id, gl_code, gl_name, opening_balance, debit, credit, closing_balance, created_at
```

#### 4. **gl_provisions** (REDESIGNED - This is now JOURNAL ENTRIES)
```
prov_id (INTEGER, PRIMARY KEY)
period_id (INTEGER, FK) → periods.period_id
description (TEXT) - e.g., "ABC Supplies - Office Stationery"
debit_account (TEXT) - GL Code for debit side (e.g., 5101 - Office Supplies)
credit_account (TEXT) - GL Code for credit side (e.g., 2101 - Accrued Liabilities)
debit_name (TEXT) - Account name for debit
credit_name (TEXT) - Account name for credit
amount (REAL) - Single amount (appears as DR in one column, CR in another)
vendor_name (TEXT) - If vendor accrual, store vendor name here
month_year (TEXT) - e.g., "Jun-2026" (needed to show monthly aging)
status (TEXT) - "Pending", "Paid", "Partial"
created_by (TEXT)
created_at (TIMESTAMP)
```

**Important:** The same record appears in expense pivot as both DR and CR

#### 5. **expense_schedule** (UNCHANGED)
```
exp_id, period_id, gl_code, account_name, vendor_name, expense_amount, description, created_at
```

#### 6. **trial_balance_final** (MODIFIED - Only created if GL_MAPPING exists)
```
final_tb_id, period_id, gl_code, gl_name, mis_head, raw_closing_balance, provision_amount, final_closing_balance, created_at
```

#### 7. **users** (UNCHANGED)
```
user_id, username, email, role, created_at
```

---

## 📁 **UPDATED PROJECT STRUCTURE**

```
tjc_finance_mis/
├── app_bootstrap.py
├── database.py
├── tjc_finance_mis.db
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── period_management.html
│   ├── gl_mis_mapping.html
│   │   └── [NEW] gl_mapping_bulk_upload.html
│   ├── trial_balance_import.html
│   ├── gl_provisions.html (REDESIGNED)
│   ├── gl_provisions_monthly_aging.html (NEW)
│   ├── final_trial_balance.html (Optional - only if mapping exists)
│   ├── expense_schedule_import.html
│   ├── expense_pivot_enhanced.html
│   ├── vendor_alignment.html
│   ├── income_statement.html (Conditional)
│   ├── balance_sheet.html (Conditional)
│   ├── financial_ratios.html (Conditional)
│   ├── variance_analysis.html (Conditional)
│   ├── 404.html
│   └── 500.html
└── static/
    └── (Bootstrap from CDN)
```

---

## 🔧 **UPDATED CORE FUNCTIONS**

### database.py Changes

```python
# GL MAPPING - Now Optional with Bulk Upload Support

def import_gl_mapping_bulk(df_mappings):
    """Bulk upload GL mappings from Excel sheet"""
    # Columns: GL Code, GL Name, MIS Head, Category
    for _, row in df_mappings.iterrows():
        add_gl_mis_mapping(
            row.get('GL Code'),
            row.get('GL Name'),
            row.get('MIS Head'),
            row.get('Category', '')
        )

def get_mapping_status(period_id):
    """Check if GL mapping exists for the period"""
    mappings = get_gl_mis_mapping()
    return len(mappings) > 0  # Returns bool: True if mappings exist


# GL PROVISIONS - Redesigned as Journal Entries

def add_gl_provision_jv(period_id, debit_account, credit_account, 
                        debit_name, credit_name, amount, 
                        description, vendor_name=None, 
                        month_year=None, created_by=None):
    """Add a journal entry style provision (Debit/Credit pair)"""
    # Stores as single row but represents DR/CR pair
    # Example:
    #   DR: 5101 (Office Supplies)
    #   CR: 2101 (Accrued Liabilities)
    #   Amount: 2500
    # This creates payable aging

def get_gl_provisions_monthly_aging(period_id, vendor_name=None):
    """Get GL provisions in monthly aging format"""
    # Returns DataFrame with columns:
    # Vendor | Account Code | Description | Jun-2026 | Jul-2026 | Aug-2026 | Total
    # ABC    | 5101/2101    | Office      | 2500     | -2500    | 0        | 0
    #
    # Where: Positive = DR (Expense/Asset), Negative = CR (Liability)

def get_previous_month_provisions(period_id):
    """Get all provisions from previous months (for visibility)"""
    # Shows aging of payables
    # User sees: What was owed last month, what was paid, what remains

def update_provision_status(prov_id, new_status):
    """Update status: Pending → Paid → Partial"""
    # Helps track which vendors have been paid


# CONDITIONAL FUNCTIONS - Only call if mapping exists

def calculate_final_trial_balance(period_id):
    """Only works if GL_MAPPING records exist"""
    if not get_mapping_status(period_id):
        return False  # Skip final TB calculation
    # Otherwise proceed with calculation

def get_mis_summary(period_id):
    """Only works if GL_MAPPING exists"""
    if not get_mapping_status(period_id):
        return pd.DataFrame()  # Return empty
```

---

## 🔄 **CORRECTED MONTHLY WORKFLOW**

### Month 1: June 2026

#### **Step 1: Setup (One-time)**
```
URL: /period-management
1. Create Period: "Jun-2026"
2. [SKIP GL Mapping for now - will do later]
3. [SKIP Trial Balance - will import monthly as recurring]
```

#### **Step 2: Import Trial Balance**
```
URL: /trial-balance-import
1. Select Period: "Jun-2026"
2. Upload Excel (TB-UK sheet)
   Columns: GL Code, GL Name, Opening, Debit, Credit, Closing
3. System stores raw data
```

#### **Step 3: Import Expense Schedule**
```
URL: /expense-schedule-import
1. Select Period: "Jun-2026"
2. Upload Excel
   Columns: Ledger account, Account name, Vendor name, Amount, Description
3. System shows all vendor expenses
```

#### **Step 4: Add Vendor Accruals (GL Provisions)**
```
URL: /gl-provisions (REDESIGNED)

Example - ABC Supplies owes 2,500:
├─ Description: "ABC Supplies - Office Stationery"
├─ Debit Account: 5101 (Office Supplies)
├─ Credit Account: 2101 (Accrued Liabilities)
├─ Amount: 2500
├─ Vendor Name: ABC Supplies
├─ Month: Jun-2026
└─ Status: Pending

Example - Manual JV for depreciation:
├─ Description: "Depreciation Expense"
├─ Debit Account: 5150 (Depreciation Expense)
├─ Credit Account: 1500 (Accumulated Depreciation)
├─ Amount: 5000
├─ Vendor Name: [blank]
├─ Month: Jun-2026
└─ Status: N/A

Result: Two rows added to gl_provisions table
```

#### **Step 5: View Monthly Aging Report**
```
URL: /gl-provisions-monthly-aging

Display:
┌─────────────────────────────────────────────────────┐
│ Vendor Name    │ Jun-2026 │ Jul-2026 │ Aug-2026 │ Total
├─────────────────────────────────────────────────────┤
│ ABC Supplies   │ 2,500    │ 0        │ 0        │ 2,500
│ City Power     │ 15,000   │ 15,000   │ 0        │ 30,000
│ Quick Repairs  │ 5,000    │ -5,000   │ 0        │ 0 (Paid)
└─────────────────────────────────────────────────────┘

Interpretation:
- Positive amount = Money owed (Accrued Liability)
- Negative amount = Payment made (reduce liability)
- 0 = Fully paid
```

#### **Step 6: Financial Reports (OPTIONAL)**
```
[ONLY if GL Mapping has been done]

URL: /final-trial-balance
1. Click "Calculate Final TB"
   Result: TB + Provisions + MIS mapping

URL: /income-statement
[Only available if GL mapping exists]

Otherwise: Skip to expense pivot
```

#### **Step 7: Expense Pivot Analysis**
```
URL: /expense-pivot
1. Click Period Button: "📅 Jun-2026"
2. View all expenses by vendor
   [This works REGARDLESS of GL Mapping]
```

---

### Month 2: July 2026 (Recurring Process)

#### **Step 1: Create New Period**
```
URL: /period-management
1. Create Period: "Jul-2026"
```

#### **Step 2: Import Trial Balance (New Month)**
```
URL: /trial-balance-import
1. Upload July TB (same sheet name: TB-UK)
```

#### **Step 3: Import Expense Schedule (New Month)**
```
URL: /expense-schedule-import
1. Upload July expense data
```

#### **Step 4: Add Provisions for July**
```
URL: /gl-provisions
1. ABC Supplies paid in full: DR 2101 / CR 1000 (Bank) = -2500 (negative because it's payment)
2. City Power still owes: DR 5102 / CR 2101 = 15000
3. Continue with new vendors...

Note: June provisions STILL VISIBLE
```

#### **Step 5: View Full Aging (History)**
```
URL: /gl-provisions-monthly-aging

Display:
┌───────────────────────────────────────────────────────┐
│ Vendor Name    │ Jun-2026 │ Jul-2026 │ Total Owing
├───────────────────────────────────────────────────────┤
│ ABC Supplies   │ 2,500    │ -2,500   │ 0 (Paid)
│ City Power     │ 15,000   │ 15,000   │ 30,000 (Owing)
│ Quick Repairs  │ 5,000    │ -5,000   │ 0 (Paid)
└───────────────────────────────────────────────────────┘

This shows entire payment history!
```

---

## 🎯 **GL MAPPING - WHEN YOU'RE READY**

### Option 1: Single Entry (Ad-hoc)
```
URL: /gl-mis-mapping
1. Click "Add Mapping"
2. GL Code: 5101
3. GL Name: Office Supplies
4. MIS Head: Operating Expenses
5. Category: Overhead
6. Click Add
```

### Option 2: Bulk Upload (Recommended)
```
URL: /gl-mis-mapping-bulk (NEW)
1. Click "Upload Mappings Sheet"
2. Upload Excel with columns:
   - GL Code
   - GL Name
   - MIS Head
   - Category

Excel format:
┌──────────────┬───────────────┬─────────────────────┬──────────┐
│ GL Code      │ GL Name       │ MIS Head            │ Category │
├──────────────┼───────────────┼─────────────────────┼──────────┤
│ 5101         │ Office Supply │ Operating Expenses  │ Overhead │
│ 5102         │ Utilities     │ Operating Expenses  │ Overhead │
│ 5103         │ Rent          │ Operating Expenses  │ Overhead │
│ 1000         │ Cash          │ Assets              │ Current  │
│ 2101         │ Accrued Liab  │ Liabilities         │ Current  │
│ 4000         │ Sales         │ Revenue             │ Income   │
└──────────────┴───────────────┴─────────────────────┴──────────┘

3. Click Upload
4. System will show: "✓ 50 GL mappings imported!"
```

### After Mapping is Done:
- Final Trial Balance becomes available
- Financial reports become available
- Expense Pivot still works (was always available)

---

## 📊 **CORRECTED DATA FLOW**

### Two Independent Paths

#### **Path 1: Expense Tracking (ALWAYS Available)**
```
Period → Expense Import → Expense Pivot → Vendor Aging
                                         (Debit/Credit in GL Provisions)
```

#### **Path 2: Financial Reporting (Optional, requires GL Mapping)**
```
Period → TB Import → [Optional: GL Mapping] → Final TB → P&L, Balance Sheet
              ↓
         GL Provisions ──┘
```

---

## 🔑 **KEY DIFFERENCES FROM v1.0**

| Feature | v1.0 | v2.0 | Impact |
|---------|------|------|--------|
| GL Mapping | **Mandatory** | **Optional** | Can use system without it |
| GL Provisions | Single amount | **Debit/Credit pair** | More accurate accounting |
| Bulk Upload | No | **Yes** | Faster GL mapping setup |
| Monthly Aging | Not shown | **Visible** | Track vendor payables history |
| Previous Months | Deleted | **Retained** | Full audit trail |
| Financial Reports | Always | **Conditional** | Only available if GL mapping done |
| Expense Pivot | Dependent on TB | **Independent** | Works anytime |

---

## 💾 **DATABASE UPDATES NEEDED**

### Modify `gl_provisions` table:

**Old Schema:**
```sql
CREATE TABLE gl_provisions (
    prov_id INTEGER PRIMARY KEY,
    period_id INTEGER,
    gl_code TEXT,
    provision_amount REAL,
    provision_type TEXT,
    description TEXT,
    created_by TEXT,
    created_at TIMESTAMP,
    FOREIGN KEY(period_id) REFERENCES periods(period_id)
)
```

**New Schema:**
```sql
CREATE TABLE gl_provisions (
    prov_id INTEGER PRIMARY KEY,
    period_id INTEGER,
    description TEXT,                    -- "ABC Supplies - Office Stationery"
    debit_account TEXT,                 -- "5101"
    credit_account TEXT,                -- "2101"
    debit_name TEXT,                    -- "Office Supplies"
    credit_name TEXT,                   -- "Accrued Liabilities"
    amount REAL,                        -- Single amount (appears as DR and CR)
    vendor_name TEXT,                   -- Optional, for vendor accruals
    month_year TEXT,                    -- "Jun-2026"
    status TEXT,                        -- "Pending", "Paid", "Partial"
    created_by TEXT,
    created_at TIMESTAMP,
    FOREIGN KEY(period_id) REFERENCES periods(period_id)
)
```

---

## 🎯 **SUMMARY OF CHANGES**

1. ✅ GL Mapping made OPTIONAL (not required upfront)
2. ✅ GL Mapping bulk upload added
3. ✅ GL Provisions redesigned as Journal Entries (Debit/Credit pairs)
4. ✅ Monthly aging view added (see all months side-by-side)
5. ✅ Previous month provisions retained (not deleted)
6. ✅ Vendor payables tracking added
7. ✅ Financial reports conditional (only if mapping exists)
8. ✅ Expense pivot always available (independent of mapping)

---

**This corrected v2.0 matches your actual workflow and business needs!**
