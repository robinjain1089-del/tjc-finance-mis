# Migration Guide: SQLite → SharePoint/Microsoft 365 Lists

## Overview

**Your Goal:** Move from single-user local SQLite to multi-user SharePoint Lists (admin, posting person, MIS preparer, with edit/review/admin roles).

**Good News:** Your system is designed for this. **ONLY `storage_layer.py` needs to change.** Everything else stays the same.

---

## What Changes, What Doesn't

### ✓ NO CHANGES NEEDED
- `calculation_layer.py` — All business logic stays identical
- `run_mis.py` — Interface stays the same
- Database structure — Same 7 tables, same logic
- Monthly workflow — Same steps you're doing now

### ✗ MUST CHANGE
- `storage_layer.py` — Swap SQLite code for SharePoint List API calls

---

## Step-by-Step Migration (You can do this without a developer)

### Phase A: Prepare SharePoint (Admin Setup)

**What you're creating:**
- Microsoft 365 site (or use existing site)
- 7 SharePoint Lists (one per table in your SQLite db)

**Lists to Create (in SharePoint):**

1. **GL-MIS Mapping**
   - Columns: GL Code, GL Name, MIS Head

2. **Trial Balance Raw**
   - Columns: Period, GL Code, GL Name, Opening Balance, Debit, Credit, Closing Balance, Imported At

3. **Adjustments**
   - Columns: Period, GL Code, Amount, Remark, Created By, Created At

4. **Final Closing** (calculated, auto-fill)
   - Columns: Period, GL Code, Raw Closing, Adjustment, Final Closing, Calculated At

5. **MIS Report** (calculated, auto-fill)
   - Columns: Period, MIS Head, Total Amount, Calculated At

6. **Expense Details**
   - Columns: Journal Number, Voucher, Date, GL Code, Account Name, Amount, Vendor Name, Description, Imported At

7. **Expense Pivot** (calculated, auto-fill)
   - Columns: Period, Account Name, Vendor Name, Actual Amount, Provision Amount, Variance, Calculated At

**Steps:**
1. Open your Microsoft 365 site in SharePoint
2. Create a new List for each table above
3. Add columns with exact names (copy-paste from above to avoid typos)
4. Done. Lists are ready.

---

### Phase B: Update `storage_layer.py` (The Only Code Change)

**Current structure:**
```python
# Storage layer TODAY (SQLite)
import sqlite3

def init_database():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('CREATE TABLE ...')  ← SQLite syntax
    conn.commit()
    conn.close()

def insert_gl_mis_mapping(gl_code, gl_name, mis_head):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO ...', (...))  ← SQLite syntax
    conn.commit()
    conn.close()
```

**What to replace it with:**
```python
# Storage layer AFTER migration (SharePoint Lists)
from office365.sharepoint.client_context import ClientContext
from office365.sharepoint.lists.list import List

def init_database():
    # SharePoint doesn't need "init" — lists already exist
    # Just connect to site
    ctx = ClientContext(SHAREPOINT_SITE_URL).with_credentials(credentials)
    # Test connection
    ctx.web.get().execute_query()
    print("Connected to SharePoint")

def insert_gl_mis_mapping(gl_code, gl_name, mis_head):
    ctx = ClientContext(SHAREPOINT_SITE_URL).with_credentials(credentials)
    list_obj = ctx.web.lists.get_by_title("GL-MIS Mapping")
    item_properties = {
        'GLCode': gl_code,
        'GLName': gl_name,
        'MISHead': mis_head
    }
    list_obj.add_item(item_properties).execute_query()
```

**Full replacement guide below...**

---

## Complete `storage_layer.py` Replacement

Replace the entire file with this template:

```python
"""
STORAGE LAYER - SharePoint Lists Version
==========================================
Same interface as SQLite version, but uses SharePoint Lists instead.
"""

from office365.sharepoint.client_context import ClientContext
from office365.runtime.auth.user_credential import UserCredential
import os

# Configuration (YOU FILL THESE IN)
SHAREPOINT_SITE_URL = "https://[your-tenant].sharepoint.com/sites/[your-site]"
SHAREPOINT_USERNAME = "your-email@company.com"
SHAREPOINT_PASSWORD = "your-password"  # Or use app-based auth

# List names (created in SharePoint)
LIST_GL_MIS_MAPPING = "GL-MIS Mapping"
LIST_TRIAL_BALANCE = "Trial Balance Raw"
LIST_ADJUSTMENTS = "Adjustments"
LIST_FINAL_CLOSING = "Final Closing"
LIST_MIS_REPORT = "MIS Report"
LIST_EXPENSE_DETAILS = "Expense Details"
LIST_EXPENSE_PIVOT = "Expense Pivot"

def get_context():
    """Create authenticated SharePoint connection."""
    creds = UserCredential(SHAREPOINT_USERNAME, SHAREPOINT_PASSWORD)
    return ClientContext(SHAREPOINT_SITE_URL).with_credentials(creds)

def init_database():
    """Test connection to SharePoint."""
    try:
        ctx = get_context()
        ctx.web.get().execute_query()
        print("✓ Connected to SharePoint")
    except Exception as e:
        print(f"✗ SharePoint connection failed: {e}")

def insert_gl_mis_mapping(gl_code, gl_name, mis_head):
    """Store GL → MIS mapping in SharePoint List."""
    ctx = get_context()
    list_obj = ctx.web.lists.get_by_title(LIST_GL_MIS_MAPPING)
    item_properties = {
        'GLCode': gl_code,
        'GLName': gl_name,
        'MISHead': mis_head
    }
    list_obj.add_item(item_properties).execute_query()

def insert_trial_balance(period, gl_code, gl_name, opening, debit, credit, closing):
    """Store raw trial balance."""
    ctx = get_context()
    list_obj = ctx.web.lists.get_by_title(LIST_TRIAL_BALANCE)
    item_properties = {
        'Period': period,
        'GLCode': gl_code,
        'GLName': gl_name,
        'OpeningBalance': opening,
        'Debit': debit,
        'Credit': credit,
        'ClosingBalance': closing
    }
    list_obj.add_item(item_properties).execute_query()

def insert_adjustment(period, gl_code, amount, remark, created_by=None):
    """Store adjustment entry."""
    ctx = get_context()
    list_obj = ctx.web.lists.get_by_title(LIST_ADJUSTMENTS)
    item_properties = {
        'Period': period,
        'GLCode': gl_code,
        'Amount': amount,
        'Remark': remark,
        'CreatedBy': created_by or "System"
    }
    list_obj.add_item(item_properties).execute_query()

# ... (continue for all other functions, replacing SQLite code with SharePoint List calls)
```

**Key differences:**
- SQLite: `sqlite3.connect()` → SharePoint: `ClientContext(URL).with_credentials()`
- SQLite: `c.execute('INSERT ...')` → SharePoint: `list_obj.add_item(item_properties)`
- SQLite: `conn.commit()` → SharePoint: `.execute_query()`

---

## Roles & Permissions (Multi-User Setup)

Once on SharePoint, you can set up roles:

| Role | Can Do |
|------|--------|
| **Admin** (You) | View all, edit all, delete, configure lists |
| **Entry Person** | Add new rows to Adjustments, Expense Details only |
| **MIS Preparer** | View all, run recalculations (via button in interface) |
| **Reviewer** | View all, comment (read-only) |

**In SharePoint:** Site → Settings → Permissions → Assign roles to each person

---

## Data Migration: SQLite → SharePoint

When you're ready to switch:

1. **Export SQLite** (today's data)
   ```python
   # Read from mis_database.db
   df = pd.read_sql('SELECT * FROM gl_mis_mapping', conn)
   df.to_excel('gl_mis_mapping_export.xlsx')
   # (repeat for all 7 tables)
   ```

2. **Import to SharePoint**
   ```
   In each SharePoint List:
   - Click "Import" (or use Power Automate)
   - Upload your exported Excel files
   - Map columns
   - Done
   ```

3. **Backup Old SQLite**
   ```
   Rename: mis_database.db → mis_database.db.backup
   (Keep it for reference)
   ```

---

## Testing the Migration

Before switching your real work:

1. Set up test lists in SharePoint (same 7 lists, names like "TEST-GL-MIS Mapping")
2. Point new `storage_layer.py` to test lists
3. Run `run_mis.py` → Menu 1 → Load mapping
4. Verify data appears in SharePoint List
5. Run Menu 2 → Import TB
6. Verify TB rows appear in SharePoint
7. Run Menu 6 → Recalculate
8. Verify calculations work

If all works, delete test lists and point to production lists.

---

## Troubleshooting Migration

### "Cannot connect to SharePoint"
- Check URL is correct (must include `/sites/[sitename]`)
- Check credentials are correct
- Check you have permission to the site
- Try authentication in browser first to confirm

### "Column names don't match"
- In SharePoint, column names must match exactly: `GLCode` (not `GL_Code`)
- Copy-paste column names from this guide into SharePoint

### Data not appearing after import
- Check that you're querying the correct list name
- In SharePoint, view the list → verify rows are there
- Check user account has read permission on list

---

## Staying Compatible (Design Notes)

Your current system is designed to stay compatible:

1. **Same 7 tables** — No schema changes needed
2. **Same function names** — `insert_trial_balance()` works the same
3. **Same parameters** — Call with same data, just different backend
4. **Same calculations** — `calculation_layer.py` doesn't change at all

This is why the layered architecture matters!

---

## Libraries You'll Need

For SharePoint Lists access:

```bash
pip install office365-rest-python-client
```

Or if using alternative (e.g., Microsoft Graph API):

```bash
pip install msgraph-core
```

---

## Example: Full Storage Layer with SharePoint

A complete working example for one function:

```python
# TODAY (SQLite)
def get_trial_balance(period, gl_code=None):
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

# AFTER MIGRATION (SharePoint)
def get_trial_balance(period, gl_code=None):
    ctx = get_context()
    list_obj = ctx.web.lists.get_by_title(LIST_TRIAL_BALANCE)
    
    if gl_code:
        items = list_obj.items.filter(f"Period eq '{period}' and GLCode eq '{gl_code}'")
    else:
        items = list_obj.items.filter(f"Period eq '{period}'")
    
    items.get().execute_query()
    return items
```

**Interface is the same** — `calculation_layer.py` calls either one, doesn't matter.

---

## When You're Ready

1. Create the SharePoint lists (you'll do this)
2. Send me an updated `storage_layer.py` when you're ready
3. Test with test lists first
4. Switch to production lists
5. Celebrate — multi-user system live!

**Timeline:** This migration is straightforward once you have SharePoint lists set up. Should take a few hours of testing, no developer needed.

---

## Questions?

Bring back this guide when you're ready to migrate. We'll work through it step-by-step.
