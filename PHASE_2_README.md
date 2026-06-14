# TJC Finance MIS - Phase 2 Documentation

## Overview

Phase 2 is the **core MIS system** with clean layered architecture:

```
┌─────────────────────────────────────┐
│    Interface Layer (run_mis.py)     │
│  Simple menu, no coding needed      │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  Calculation Layer (calculation_...) │
│  Pure business logic, no SQL         │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│  Storage Layer (storage_layer.py)   │
│  SQLite database, all DB operations │
└─────────────────────────────────────┘
```

**Key Architecture Principle:**
- Calculation logic calls storage functions but never writes SQL
- Swapping SQLite for SharePoint = ONLY update `storage_layer.py`
- Everything else stays the same

---

## How to Use (Monthly Workflow)

### 1. Start the Application

```bash
python run_mis.py
```

You'll see a menu. No code editing needed — just pick options.

### 2. Monthly Procedure (Each month, repeat this)

**First time setup (one-time):**
1. Menu option **1**: Load GL-MIS Mapping
   - Option (a): Manually enter GL codes and MIS heads
   - Option (b): (Phase 3) Auto-import from TB-UK Excel
2. Verify mapping is complete

**Each month:**

**Step A: Import Trial Balance**
- Menu **2**: Import Trial Balance
- Provide path to: `Trial balance_15 Apr.xlsx` (from D365)
- System stores raw TB tagged with month (e.g., 2026-03)

**Step B: Enter Adjustments (Provisions)**
- Menu **4**: Enter Adjustment
- For each provision you're creating:
  - Enter GL code (e.g., 5555001)
  - Enter amount (e.g., -10000 for expense provision)
  - Enter description (e.g., "Q4 vendor disputes")
- System stores adjustment

**Step C: Recalculate Period**
- Menu **6**: Recalculate Period
- System automatically:
  1. Calculates Final Closing = Raw TB + Adjustments (per GL)
  2. Maps GL → MIS head, aggregates to MIS report
  3. Builds expense pivot (Account + Vendor × Month)
  4. Flags any unmapped GLs

**Step D: View Reports**
- Menu **7**: View MIS Report → See balance sheet by MIS head
- Menu **8**: View Expense Pivot → See provision-vs-actual by vendor

---

## Database Structure (storage_layer.py)

**File location:** `mis_database.db` (SQLite, single local file)

### Tables and What They Store

| Table | What It Stores | Key Fields |
|-------|---|---|
| `gl_mis_mapping` | GL code → MIS head mapping | gl_code, mis_head |
| `trial_balance_raw` | Raw TB from D365 (period-tagged) | period, gl_code, closing_balance |
| `adjustments` | Provision entries you create | period, gl_code, amount, remark |
| `final_closing` | CALCULATED: Raw + Adjustment | period, gl_code, raw_closing, adjustment, final_closing |
| `mis_report` | CALCULATED: GL aggregated to MIS head | period, mis_head, total_amount |
| `expense_details` | Line-item expenses from D365 | date, account_name, vendor_name, amount |
| `expense_pivot` | CALCULATED: (Account+Vendor) × Month pivot | period, account_name, vendor_name, actual_amount, provision_amount |

**Tables marked "CALCULATED":** System fills these after you import data and enter adjustments. Don't edit manually.

---

## Calculation Logic (calculation_layer.py)

### Core Formula (The Heart)

```
Final Closing Balance (per GL) = Raw Trial Balance Closing + Adjustment Entry
```

For each GL code:
1. Get raw closing balance from TB
2. Get adjustment amount (provision) if exists
3. Add them → Final Closing

### Then Map to MIS

For each MIS head:
1. Find all GL codes mapped to it
2. Sum their final closing balances
3. Store as MIS head total

### Expense Pivot

For each (Account Name, Vendor Name) pair:
1. Sum all expense amounts from line items for that month
2. Store as "Actual" in pivot
3. (Phase 4) Add provision amount next to it

---

## Files You Have

```
C:\Users\robin.jain\OneDrive - Vaibhav Global Limited\Documents\Claude\Projects\TJC Finance MIS\
├── storage_layer.py           ← SQLite database + functions
├── calculation_layer.py        ← Pure business logic
├── run_mis.py                 ← Menu interface (RUN THIS)
├── mis_database.db            ← Created automatically
├── PHASE_2_README.md          ← This file
└── MIGRATION_GUIDE.md         ← How to move to SharePoint (below)
```

---

## Example: Your First Month

**Scenario:** March 2026 closing

### 1. Setup GL-MIS Mapping (one time)
```
Menu → 1 → a
GL Code: 1111020
GL Name: Gross block building
MIS Head: Fixed Assets
(repeat for all GLs)
```

### 2. Import Trial Balance
```
Menu → 2
Period: 2026-03
File path: C:\...\Trial balance_15 Apr.xlsx
```
System reads 264 GL accounts, stores them tagged as "2026-03"

### 3. Enter Adjustments
```
Menu → 4
Period: 2026-03

GL Code: 5555001
Amount: -10000
Remark: Q4 vendor provision - dispute cases
```

### 4. Recalculate
```
Menu → 6
Period: 2026-03
```
System:
- Takes GL 1111020: Raw 1,516,365 + no adjustment = 1,516,365 Final
- Takes GL 5555001: Raw 0 + (-10000) = -10000 Final
- Maps 1111020 → "Fixed Assets", 5555001 → "Provisions"
- Creates MIS line: "Fixed Assets" = 1,516,365, "Provisions" = -10000

### 5. View Reports
```
Menu → 7
Period: 2026-03

Output:
MIS Report for 2026-03
Fixed Assets                            1,516,365.00
Provisions                                -10,000.00
... (all MIS heads)
TOTAL                                   ... (sum)
```

---

## Handling New Periods

Each month has its own data. System stores everything tagged by period:
- `2026-01` = January 2026
- `2026-02` = February 2026
- `2026-03` = March 2026

To close a new month:
1. Menu **2**: Import new TB (it auto-tags with period you enter)
2. Menu **4**: Enter new adjustments
3. Menu **6**: Recalculate the new period
4. No changes needed to old periods

---

## Data Backup

Your `mis_database.db` file contains everything. **Backup this file weekly:**

```
Copy: C:\...\TJC Finance MIS\mis_database.db
To:   C:\...\Backup\mis_database_2026-03-backup.db
```

It's a SQLite file — you can email it, copy it, restore it anytime.

---

## Troubleshooting

### Menu option doesn't work
- Make sure you're running `python run_mis.py` in the folder with all 3 .py files
- Windows: Open command prompt, navigate to folder, type: `python run_mis.py`
- Mac/Linux: Same, or `python3 run_mis.py`

### Excel file won't import
- Check column headers match exactly (MainAccount, Name, Debit, Credit, Closing balance)
- File must be .xlsx (Excel format)
- Try opening the file in Excel first to confirm it's not corrupted

### GL code shows as unmapped
- Menu **1**: Add the GL code to mapping manually, or
- Check that GL code is spelled identically in both places

### Numbers don't match my Excel
- Run Menu **3** or **7** to view what system has
- Check period is correct (2026-03 vs 2026-3, etc.)
- Verify adjustments were entered (Menu **5**)

---

## Next Phases (Coming)

- **Phase 3:** Expense pivot helper (auto-build from vendor master, missing provision flags)
- **Phase 4:** Vendor name matching, suggestion system
- **Phase 5:** Reports, drill-down, Excel/PDF export, dashboards
- **Phase 6:** Audit log, migration guide to SharePoint

---

## Summary

**What you have:**
✓ SQLite database (clean, local, easy to backup)
✓ Pure calculation logic (separate from storage)
✓ Simple menu interface (no coding)
✓ Monthly workflow ready to go

**What you do each month:**
1. Import raw TB
2. Enter adjustments
3. Recalculate
4. View reports

**No manual code editing ever needed.**
