# TJC Finance MIS - Simple Workflow & Logic
**Explained in Plain English (No Technical Jargon)**

---

## 📋 **WHAT IS THIS SYSTEM?**

Think of it as a **Monthly Financial Record Keeper** that helps you:
1. Upload your accounting data from Excel
2. Organize expenses by vendor
3. Track money owed and paid
4. Generate financial reports

It's like maintaining a filing cabinet, but digital and organized.

---

## 🎯 **MAIN OBJECTIVE**

**Every Month, You Need To:**
1. Upload trial balance (accounting data)
2. Upload expense details (who you paid, how much)
3. Track what you owe vendors (payables)
4. Generate financial statements

**This system automates all of that.**

---

## 🏠 **PART 1: UNDERSTANDING THE DASHBOARD**

### What You See When You Log In:

```
DASHBOARD
├─ Statistics (4 boxes showing numbers)
│  ├─ Active Periods: How many months you've set up
│  ├─ GL Mappings: How many GL codes you've organized
│  ├─ Provisions: How many payments/adjustments you've recorded
│  └─ System Status: Ready or Not Ready
│
└─ Quick Start Guide (6 steps to follow)
```

**Real Example:**
```
You login and see:
- 3 Active Periods (June, July, August)
- 50 GL Mappings (you've mapped 50 GL codes)
- 25 Provisions (you've recorded 25 vendor payments)
- Status: Ready ✓
```

---

## 📅 **PART 2: CREATE A NEW MONTH**

### Screen: "Period Management"

**What It Does:**
Creates a new month/financial period in the system

**Step-by-Step What Happens:**

```
1. You click "Create New Period"
2. Form appears with 2 fields:
   ├─ Period Name (e.g., "June 2026", "Jun-26", "2026-03")
   └─ Period Date (e.g., 30/06/2026)
3. You fill in the fields
4. You click "Create"
5. System says: "✓ Period created!"
6. New period appears in the list below
```

**Why We Do This:**
- System needs to know which month/year you're working on
- Each month is separate (June data ≠ July data)
- Helps organize everything by time

**Real Example:**
```
User enters: "June 2026" and "30/06/2026"
System stores this and now you can upload June data
```

---

## 🔗 **PART 3: GL CODES MAPPING (OPTIONAL - CAN DO LATER)**

### What is a GL Code?

**GL = General Ledger**

In your accounting system, every account has a code:
- 5101 = Office Supplies
- 5102 = Utilities
- 5103 = Rent
- 1000 = Cash
- 2101 = Accrued Liabilities (money you owe)
- 4000 = Sales Revenue

**Why Map It?**
When you want financial reports (P&L, Balance Sheet), system needs to know:
- Which GL codes are Revenue?
- Which are Expenses?
- Which are Assets?
- Which are Liabilities?

### Screen: "GL-MIS Mapping" (Two Options)

#### **Option 1: Single Entry**
```
1. Click "Add Mapping"
2. Form appears:
   ├─ GL Code: 5101
   ├─ GL Name: Office Supplies
   ├─ MIS Head: Operating Expenses (What category is it?)
   └─ Category: Overhead (Optional sub-category)
3. Click Add
4. System stores it
```

#### **Option 2: Bulk Upload (FASTER)**
```
1. Prepare Excel file with columns:
   GL Code | GL Name | MIS Head | Category
   5101    | Office  | Op Exp   | Overhead
   5102    | Util    | Op Exp   | Overhead
   4000    | Sales   | Revenue  | Income

2. Click "Upload Mappings Sheet"
3. Select file
4. Click Upload
5. System says: "✓ 50 GL mappings imported!"
```

**Important:** You can do this anytime (now or later). Not required to start.

**Real Example:**
```
Your Excel file has 50 GL codes
You upload it once
System remembers it forever
Next month, you just upload data, mapping is already there
```

---

## 📊 **PART 4: UPLOAD TRIAL BALANCE**

### What is Trial Balance?

Your **accounting system exports a report** that shows:
- All GL codes
- How much debit/credit for each
- Opening balance, closing balance

### Step-by-Step: Upload Trial Balance

```
Screen: "Trial Balance Import"

1. You have Excel file from your accounting system
   (Usually exported from Dynamics 365 or similar)

2. File structure should be:
   Sheet name: "TB-UK"
   Columns: GL Code | GL Name | Opening Balance | Debit | Credit | Closing Balance
   
   Example:
   1000 | Cash          | 50000  | 10000 | 5000  | 55000
   5101 | Office Supply | 0      | 2500  | 0     | 2500
   2101 | Accrued Liab  | 0      | 0     | 5000  | -5000

3. In system:
   ├─ Select Period: "June 2026"
   ├─ Click "Choose File" 
   ├─ Select your Excel file
   ├─ Click "Upload"
   └─ System says: "✓ 250 GL accounts imported!"

4. System stores all this data in database
```

**What Happens Behind Scenes:**
```
System reads the Excel file and:
1. Takes each GL code (1000, 5101, 2101, etc.)
2. Stores the name, opening balance, debit, credit, closing balance
3. Links it to the period (June 2026)
4. Saves in database for later use
```

**Real Example:**
```
Your trial balance has 250 GL accounts
You upload it once for June
System shows: "✓ 250 accounts imported!"
All 250 accounts now in system, linked to June 2026
```

---

## 🛒 **PART 5: UPLOAD EXPENSE DETAILS**

### What is Expense Schedule?

Your **list of vendor bills/expenses** showing:
- Which GL account (5101 = Office Supplies)
- Which vendor paid it (ABC Supplies Inc)
- How much they charged
- Description of what it was

### Step-by-Step: Upload Expenses

```
Screen: "Expense Schedule Import"

1. You have Excel file with your vendor expenses
   
2. File structure:
   Columns: Ledger Account | Account Name | Vendor Name | Amount | Description
   
   Example:
   5101 | Office Supplies | ABC Supplies | 2500 | Paper and pens
   5102 | Utilities       | City Power   | 15000| Electricity bill
   5103 | Rent            | Property Mgmt| 50000| Monthly rent

3. In system:
   ├─ Select Period: "June 2026"
   ├─ Click "Choose File"
   ├─ Select Excel file
   ├─ Click "Upload"
   └─ System says: "✓ 450 expenses imported!"

4. System stores all expense details in database
```

**What Happens Behind Scenes:**
```
System reads Excel and for EACH row:
1. Takes GL code (5101, 5102, etc.)
2. Takes account name (Office Supplies, Utilities, etc.)
3. Takes vendor name (ABC Supplies, City Power, etc.)
4. Takes amount (2500, 15000, etc.)
5. Links it to the period (June 2026)
6. Saves in database
```

**Why This Matters:**
```
Later, you can:
- See all expenses from ABC Supplies: $2500
- See all expenses from City Power: $15000
- Track which vendors you owe money to
- See payment history over months
```

---

## 💳 **PART 6: EXPENSE PROVISIONS (INTELLIGENT ACCRUAL TRACKING)**

### What is an Expense Provision?

A **smart view showing**:
1. **Actual expenses** from the expense schedule (from your vendor invoices)
2. **Provision amounts** you want to accrue (money you set aside)
3. **AI suggestions** on how much to provision
4. **Monthly aging** showing what you owed last month and this month

Think of it like:
- **Row:** One vendor + one ledger account combination
- **Columns:** Actual expense amount (this month) | Provision amount (this month) | Previous month provision | Total owing

### Real Data Structure (Based on Your Excel)

Your expense data comes in like this:
```
Voucher              Date      Ledger Account          Account Name              Amount    Vendor Name
TJCL-AuditJou26-1561 31/03/26  6040010-TJCL-140-2004-2233-2501  Information Technology  17017.95  VGL India
TJCL-AdjJrnAP26-0203 31/03/26  5850010-TJCL-140-1593-2502      Digital Marketing       90267.23  Meta Platforms
TJCL-AdjJrnAP26-0199 31/03/26  5850010-TJCL-140-1590-2502      Digital Marketing       23110.56  Awin Ltd
```

System groups this by: **Ledger Account + Vendor**

### Step-by-Step: GL Provisions (Expense Provision View)

```
Screen: "GL Provisions / Expense Provisions"

What You See (SINGLE PAGE VIEW):

┌────────────────────────────────────────────────────────────────────────────────┐
│                         EXPENSE PROVISIONS TRACKER                             │
│                                 June 2026                                      │
├─────────────────────┬──────────────────┬────────────┬──────────┬──────────────┤
│ Ledger Account      │ Vendor Name      │ Actual     │ Jun      │ AI Suggested │
│ (GL Name)           │                  │ Expense    │ Provision│ Provision    │
├─────────────────────┼──────────────────┼────────────┼──────────┼──────────────┤
│ 6040010 - Info Tech │ VGL India        │ 17,017.95  │ [INPUT]  │ ✨ 17,018    │
│ 5850010 - Dig Mark  │ Meta Platforms   │ 90,267.23  │ [INPUT]  │ ✨ 90,267    │
│ 5850010 - Dig Mark  │ Awin Ltd         │ 23,110.56  │ [INPUT]  │ ✨ 23,111    │
├─────────────────────┴──────────────────┴────────────┴──────────┴──────────────┤
│ [SAVE PROVISIONS] [AI FILL ALL] [VIEW AGING] [VIEW HISTORY]                   │
└────────────────────────────────────────────────────────────────────────────────┘

What You Do:
1. Look at "Actual Expense" column (auto-filled from expense schedule)
2. Look at "AI Suggested" provision (system suggests based on actual + history)
3. Either:
   ├─ Accept AI suggestion (click it)
   ├─ Manually type amount in "Jun Provision" column
   └─ Or click "AI FILL ALL" to auto-fill all suggestions
4. Click "SAVE PROVISIONS"
5. Done!

Behind The Scenes (What the System Does):
When you save each provision, system automatically creates TWO entries:
├─ DEBIT: The Expense GL Code (from expense schedule)
│  Example: DR 5850010 - Digital Marketing Expenses
├─ CREDIT: Accrued Liability Account (2101 - fixed/auto)
│  Example: CR 2101 - Accrued Liabilities (what you owe vendors)
└─ Amount: What you entered in the provision column

Example Journal Entry Created:
Date: 30-Jun-2026
DR 5850010 - Digital Marketing    90,267.23
  CR 2101 - Accrued Liabilities              90,267.23
(To record accrual for Meta Platforms invoice)

YOU DON'T SEE THE JOURNAL ENTRY - system creates it automatically!
YOU JUST ENTER: The provision amount in one column!
```

### What the AI Suggestion Does

```
For each row, AI looks at:
1. Actual expense amount (from invoice)
2. Expense description (what was purchased)
3. Previous month amount (if it was recurring)
4. Vendor name (common vendors = predictable)
5. Ledger account (some accounts are monthly, some quarterly)

Then suggests:
- If it's a new vendor: Same as actual amount
- If it's recurring vendor: Same as last month or slightly more/less
- If description has "monthly": Full amount
- If description has "domain renewal": Only yearly, not monthly

Example:
Actual Expense: 90,267.23 (Meta Platforms - Facebook Campaigns)
Last Month Provision: 85,000
AI Suggestion: 90,267 (because it's a monthly recurring expense, use actual amount)

User can accept or change.
```

### Monthly Aging View (Same Page)

```
Click "VIEW AGING" tab:

┌────────────────────────────────────────────────────────────────────┐
│                     PAYABLES AGING SUMMARY                         │
│ (What you owed last month + what you owe this month)              │
├─────────────────────┬──────────────┬──────────────┬───────────────┤
│ Ledger Account      │ May Prov     │ Jun Prov     │ Total Owing   │
│ Vendor Name         │ (Last Month) │ (This Month) │ (Current)     │
├─────────────────────┼──────────────┼──────────────┼───────────────┤
│ 6040010 - IT        │              │              │               │
│ VGL India           │ 0            │ 17,018       │ 17,018        │
├─────────────────────┼──────────────┼──────────────┼───────────────┤
│ 5850010 - Dig Mark  │              │              │               │
│ Meta Platforms      │ 85,000       │ 90,267       │ 175,267       │
├─────────────────────┼──────────────┼──────────────┼───────────────┤
│ 5850010 - Dig Mark  │              │              │               │
│ Awin Ltd            │ 22,000       │ 23,111       │ 45,111        │
└─────────────────────┴──────────────┴──────────────┴───────────────┘

Reading This:
- Meta Platforms: We owed 85k last month, owe 90k this month = Total 175k outstanding
- Awin Ltd: We owed 22k last month, owe 23k this month = Total 45k outstanding
```

### Recording Payments (Payment Reversals)

```
When you PAY a vendor:

1. Next month's provisions page
2. For that vendor row
3. Enter NEGATIVE provision amount

Example (July):
Jun Actual: 0 (no July expense)
Jun Provision: -90,267 (we paid Meta Platforms)

System shows:
May Prov: 90,267
Jun Prov: -90,267
Total: 0 (Paid in full)

Or Partial Payment:
May Prov: 90,267
Jun Prov: -50,000 (paid partial)
Total: 40,267 (still owing)
```

---

## 🔧 **PART 6B: MANUAL PROVISIONS (Adjustment Entries)**

### What are Manual Provisions?

Non-vendor adjustment entries like:
- **Inventory Provision** - Write-down for obsolete stock
- **Bad Debt Provision** - Reserve for doubtful receivables
- **Depreciation** - Wear & tear on fixed assets
- **Amortization** - Intangible asset write-off
- **Interest Expense** - Accrued interest
- **Employee Benefits** - Accrued bonuses/leaves
- Any other manual journal entry

### Step-by-Step: Manual Provisions Page

```
Screen: "Manual Provisions / Adjustment Entries"

What You See (TABLE VIEW):

┌────────────────────────────────────────────────────────────────────────────────┐
│                         MANUAL PROVISIONS TRACKER                              │
│                                 June 2026                                      │
├─────────────────────┬──────────────────┬────────────┬──────────┬──────────────┤
│ Description/Type    │ Debit Account    │ Credit     │ Jun      │ Notes        │
│                     │ Credit Account   │ Amount     │ Provision│              │
├─────────────────────┼──────────────────┼────────────┼──────────┼──────────────┤
│ Inventory           │ DR: 5400         │ 204,930    │ [INPUT]  │ Obsolete     │
│ Provision           │ CR: 1500         │            │          │ Stock        │
├─────────────────────┼──────────────────┼────────────┼──────────┼──────────────┤
│ Bad Debt            │ DR: 5200         │ 50,000     │ [INPUT]  │ Doubtful     │
│ Provision           │ CR: 1200         │            │          │ Receivables  │
├─────────────────────┼──────────────────┼────────────┼──────────┼──────────────┤
│ Depreciation        │ DR: 5150         │ 155,018    │ [INPUT]  │ Building     │
│ Building            │ CR: 1150         │            │          │ (Annual)     │
├─────────────────────┼──────────────────┼────────────┼──────────┼──────────────┤
│ Interest Expense    │ DR: 6300         │ 473,456    │ [INPUT]  │ Loan         │
│ VGL Retail Ventures │ CR: 2200         │            │          │ Accrual      │
├─────────────────────┴──────────────────┴────────────┴──────────┴──────────────┤
│ [+ ADD NEW ENTRY] [SAVE ALL] [VIEW MONTHLY AGING]                             │
└────────────────────────────────────────────────────────────────────────────────┘

What You Do:
1. Click "+ ADD NEW ENTRY"
2. Form appears:
   ├─ Description: "Inventory Provision for Obsolete Stock"
   ├─ Debit Account: 5400 (Inventory Expense)
   ├─ Credit Account: 1500 (Inventory Reserve)
   ├─ Amount: 204,930
   └─ Notes: "Obsolete items Q1"
3. Click Add
4. Row appears in table
5. Enter provision amount for June: 204,930
6. Click "SAVE ALL"
7. Done!

Monthly Columns:
When you come back next month (July):
Same page shows:
│ Description      │ DR/CR Account │ Amount  │ May Prov │ Jun Prov │ Jul Prov │ Total
│ Inventory Prov   │ DR:5400/CR:1500│ 204,930 │ 0       │ 204,930 │ [INPUT] │ 204,930
```

### Monthly Aging for Manual Provisions

```
Click "VIEW MONTHLY AGING":

┌────────────────────────────────────────────────────────────────────┐
│               MANUAL PROVISIONS HISTORY & AGING                    │
├──────────────────┬───────────┬───────────┬───────────┬─────────────┤
│ Provision Type   │ May-2026  │ Jun-2026  │ Jul-2026  │ Total Accrued
├──────────────────┼───────────┼───────────┼───────────┼─────────────┤
│ Inventory Prov   │ 0         │ 204,930   │ 0         │ 204,930
│ Bad Debt Prov    │ 0         │ 50,000    │ 45,000    │ 95,000
│ Depreciation     │ 155,018   │ 155,018   │ 155,018   │ 465,054
│ Interest Expense │ 0         │ 473,456   │ 473,456   │ 946,912
├──────────────────┼───────────┼───────────┼───────────┼─────────────┤
│ TOTAL            │ 155,018   │ 883,404   │ 673,474   │ 1,711,896
└────────────────────────────────────────────────────────────────────┘

Reading This:
- Row 1: Inventory provision done in June only = 204,930 accrued
- Row 2: Bad debt provision - 50k in Jun, 45k in Jul = 95k total
- Row 3: Depreciation - recurring monthly = 465k total (3 months × 155k)
- Row 4: Interest expense - 473k in Jun and Jul = 946k total

Shows FULL HISTORY of all provisions across all months!
```

### Key Features

```
✓ Add/Edit/Delete manual provisions anytime
✓ Flexible Debit/Credit accounts (any GL code)
✓ Monthly columns showing history
✓ Total accrued calculation
✓ Notes field for context
✓ Can be monthly recurring or one-time
✓ Not auto-calculated - you control amounts
✓ Perfect for: Depreciation, Bad Debt, Inventory, Interest, etc.
```

### Key Features of This View

```
✓ Single page shows everything
✓ Actual expenses auto-filled (no manual entry)
✓ AI suggests provision amounts (smart)
✓ Easy to edit (just type in provision column)
✓ Shows aging (previous month + this month)
✓ Shows total owing (payables)
✓ Monthly history (can see Jan, Feb, Mar, etc.)
✓ Can record payments (negative amounts)
✓ Can export to Excel if needed
```

---

## 📅 **PART 7: VIEW MONTHLY AGING OF PAYABLES**

### What is Aging?

A **month-by-month history** of what you owed vendors

```
Screen: "Monthly Aging Report"

Display looks like:

Vendor Name | Jun-2026 | Jul-2026 | Aug-2026 | Total Owing
ABC Supplies| 2,500    | -2,500   | 0        | 0 (Paid)
City Power  | 15,000   | 15,000   | 0        | 30,000 (Owing)
Quick Repair| 5,000    | -5,000   | 0        | 0 (Paid)

Reading This:
- Row 1: ABC owed us $2500 in Jun, paid in Jul, now owes $0
- Row 2: City Power owes us $15000 in Jun, still owes in Jul = Total $30000 owed
- Row 3: Quick Repair owed $5000 in Jun, paid in Jul, now owes $0
```

**Why This Matters:**
```
At end of month, you can see:
- Who do we owe money to?
- How much do we owe?
- Who paid us already?
- Payment history
- Age of outstanding payables
```

**Real Scenario:**
```
Month: August
You check aging report
You see City Power owes $30,000 total (from Jun + Jul)
You decide to pay them this month
You record payment in GL Provisions
Aging report updates automatically
```

---

## 🧮 **PART 8: CALCULATE FINAL TRIAL BALANCE**

### What Happens Here?

System **combines three things**:
1. Raw trial balance (what you uploaded)
2. GL Provisions (adjustments and accruals)
3. GL Mappings (how you classified codes)

And creates a **final trial balance with adjustments**.

### Step-by-Step

```
Screen: "Final Trial Balance"

1. Select Period: "June 2026"

2. Click "Calculate Final TB"

3. System does this calculation:
   For EACH GL code:
   ├─ Takes closing balance from trial balance
   ├─ Adds any provisions for that GL code
   ├─ Combines them
   └─ Result = Final Balance

   Example:
   GL Code 5101 (Office Supplies):
   ├─ Raw closing balance: 2500
   ├─ Provision for 5101: +500 (another accrual)
   └─ Final: 3000

4. System shows Final Trial Balance table:
   GL Code | Name | Raw Balance | Provisions | Final Balance
   1000    | Cash | 55000      | 0         | 55000
   5101    | Off  | 2500       | 500       | 3000
   2101    | Ac L | -5000      | -2500     | -7500

5. If you added GL Mappings, it also shows:
   MIS Head | Raw Total | Prov Total | Final Total
   Assets   | 55000     | 0          | 55000
   Op Exp   | 2500      | 500        | 3000
   Liab     | -5000     | -2500      | -7500
```

**Important Note:**
```
Only works if you added GL Mappings
If no mappings: System says "Please add GL Mappings first"
But you can always add them later
```

---

## 📈 **PART 9: EXPENSE PIVOT (VENDOR ANALYSIS)**

### What is This?

A **summary of all expenses by vendor**

```
Screen: "Expense Pivot"

1. Click Period Button: "June 2026"

2. System shows:
   GL Code | Account Name | Vendor Name | Amount
   5101    | Office      | ABC Sup     | 2500
   5102    | Utilities   | City Power  | 15000
   5103    | Rent        | Property M  | 50000
   5102    | Utilities   | City Power  | 800 (another charge)

3. This shows ALL your vendor expenses for that month

4. You can click on a vendor to see details:
   - All items from that vendor
   - Total amount owed
   - Description of each charge
```

**Why This Matters:**
```
You can see:
- Who are our biggest vendors?
- How much did we spend on Office Supplies?
- Is electricity cost high?
- What did we buy from each vendor?
- Payment tracking
```

---

## 📋 **PART 10: FINANCIAL REPORTS (ONLY IF MAPPINGS EXIST)**

### What Reports Are Available?

**Only available if you've added GL Mappings**

```
1. Income Statement (P&L)
   Shows: Revenue - Expenses = Profit/Loss
   
   Example:
   Revenue:                 $100,000
   Cost of Goods Sold:      -$40,000
   Gross Profit:            $60,000
   Operating Expenses:      -$35,000
   Operating Income:        $25,000
   Finance Costs:           -$5,000
   Net Income:              $20,000

2. Balance Sheet
   Shows: Assets = Liabilities + Equity
   
   Assets:
   - Cash: $55,000
   - Inventory: $10,000
   - Total: $65,000
   
   Liabilities:
   - Accrued Payables: $7,500
   - Total: $7,500
   
   Equity:
   - Retained Earnings: $57,500
   - Total: $57,500

3. Financial Ratios
   Shows: Profitability, Liquidity, Leverage ratios
   
   - Gross Margin: 60%
   - Net Margin: 20%
   - Current Ratio: 8.67
   - Debt Ratio: 10%

4. Variance Analysis
   Shows: Actual vs Budget differences
   
   Account | Budget | Actual | Variance
   Revenue | 100k   | 105k   | +5k (Good!)
   Expense | 40k    | 38k    | -2k (Saved!)
```

---

## 🔄 **COMPLETE MONTHLY WORKFLOW**

### June 2026 (FIRST MONTH - SETUP)

```
STEP 1: SETUP
├─ Go to Period Management
└─ Create "June 2026"

STEP 2: OPTIONAL GL MAPPING
├─ Go to GL-MIS Mapping
└─ Upload GL mapping Excel (50 GL codes) - ONLY IF YOU WANT FINANCIAL REPORTS
   (Skip this if not needed)

STEP 3: UPLOAD ACCOUNTING DATA
├─ Go to Trial Balance Import
│  └─ Upload TB-UK Excel with June accounting data
└─ Go to Expense Schedule Import
   └─ Upload June expenses from your Dynamics 365 (with all vendor details)

STEP 4A: VENDOR EXPENSE PROVISIONS (AUTO-LOADED)
├─ Go to "Expense Provisions" Page
│  ├─ System AUTO-LOADS all expenses from step 3
│  ├─ For each vendor + ledger account:
│  │  ├─ Shows actual expense amount (from upload)
│  │  ├─ Shows AI suggestion (how much to provision)
│  │  └─ You enter provision amount OR click AI suggestion
│  └─ Click "SAVE PROVISIONS"
├─ Click "VIEW AGING" to see payables summary
└─ Done with vendor accruals!

STEP 4B: MANUAL ADJUSTMENT ENTRIES (DEPRECIATION, BAD DEBT, ETC.)
├─ Go to "Manual Provisions" Page
│  ├─ Existing entries show in table
│  ├─ Click "+ ADD NEW ENTRY" to add new provisions
│  │  ├─ Description: "Depreciation - Building"
│  │  ├─ Debit Account: 5150
│  │  ├─ Credit Account: 1150
│  │  └─ Amount: 155,018
│  ├─ For each entry, enter provision amount for this month
│  └─ Click "SAVE ALL"
├─ Click "VIEW MONTHLY AGING" to see all adjustment history
└─ All manual entries saved!

STEP 5: FINALIZE (OPTIONAL - ONLY IF GL MAPPING DONE)
├─ Go to Final Trial Balance
│  └─ Click "Calculate Final TB"
└─ Go to Financial Reports
   └─ View P&L, Balance Sheet, etc.
```

### July 2026 (RECURRING MONTH - VERY FAST)

```
STEP 1: CREATE NEW PERIOD
├─ Go to Period Management
└─ Create "July 2026"

STEP 2: UPLOAD NEW DATA
├─ Go to Trial Balance Import
│  └─ Upload TB-UK Excel with July data
└─ Go to Expense Schedule Import
   └─ Upload July expenses from Dynamics 365

STEP 3: ENTER PROVISIONS (SAME SMART PAGE)
├─ Go to GL Provisions
│  ├─ System shows:
│  │  ├─ May provisions (previous month) - VISIBLE FOR REFERENCE
│  │  ├─ June provisions (second previous) - VISIBLE FOR REFERENCE
│  │  ├─ July actual expenses (auto-loaded)
│  │  ├─ July AI suggestions (based on June + historical pattern)
│  │  └─ You enter provisions or accept AI suggestions
│  └─ Click "SAVE PROVISIONS"
├─ Click "VIEW AGING" - shows all months side by side
│  ├─ May balance
│  ├─ June balance
│  ├─ July balance
│  └─ Total owing TODAY
└─ Record any payments (negative provisions if you paid)

STEP 4: FINAL TB & REPORTS (IF MAPPINGS DONE)
├─ Go to Final Trial Balance
│  └─ Click "Calculate Final TB"
└─ Financial Reports
   └─ View updated reports
```

### August 2026 (NEXT MONTH - MOST EFFICIENT)

```
STEP 1: Create period
STEP 2: Upload data
STEP 3: GL Provisions screen shows:
        ├─ May provisions (if needed for reference)
        ├─ June provisions (middle month)
        ├─ July actual vs provision (see if we were accurate)
        ├─ August actual expenses (loaded)
        ├─ August AI suggestions (learns from Jun+Jul pattern!)
        └─ You review and save

STEP 4: View aging report - shows entire 4-month history

REPEAT FOREVER! Same 4 steps every month!
```

---

## 💾 **DATA STORAGE - WHERE DOES IT GO?**

### Database File: "tjc_finance_mis.db"

Location: Same folder as the system

What It Stores:
```
1. Periods (months you created)
   └─ "June 2026", "July 2026", etc.

2. GL Mappings (GL codes + classifications)
   └─ 5101 → Operating Expenses
   └─ 2101 → Accrued Liabilities
   └─ etc.

3. Trial Balance Raw (data you uploaded)
   └─ Every GL code, opening balance, closing balance

4. GL Provisions (accruals & adjustments)
   └─ Vendor accruals, manual entries, payments

5. Trial Balance Final (calculated)
   └─ Raw TB + Provisions + MIS classifications

6. Expense Schedule (vendor expenses)
   └─ Every vendor expense you uploaded

7. Users (who used the system)
   └─ Finance Team, Manager, etc.
```

**Important:**
```
All data is LOCAL (on your computer)
Nothing goes to cloud
Nothing is deleted automatically
Everything stays until YOU delete it
```

---

## 🎯 **SUMMARY: WHAT SYSTEM DOES**

```
Input:
├─ Period (month name and date)
├─ GL Codes mapping (optional)
├─ Trial Balance Excel (accounting data)
├─ Expense Schedule Excel (vendor expenses)
└─ GL Provisions (accruals & payments)

Processing:
├─ Stores everything in database
├─ Calculates final balances
├─ Groups by vendor
├─ Groups by GL code
└─ Groups by MIS head (if mapped)

Output:
├─ Monthly aging reports (what you owe vendors)
├─ Expense pivot (vendor analysis)
├─ Final trial balance (raw + adjustments)
├─ Financial statements (if GL mapping done)
└─ Historical data (for all past months)
```

---

## ❓ **IMPORTANT SETUP INFO NEEDED FROM YOU**

### **What is your Accrued Liability GL Account Number?**

For the expense provision to work automatically, you need to tell me:
- Your **Accrued Liability GL Code** (the account where vendor payables go)

Example: 2101, 220100, or whatever your system uses

This account will be:
- Automatically used as the CREDIT side of every vendor accrual
- The account that shows total money owed to vendors
- Used in reports to show current liabilities

**Please provide:** Your Accrued Liability GL code

---

## ❓ **COMMON QUESTIONS & ANSWERS**

### Q1: Do I HAVE to add GL Mapping?
**A:** No. It's optional. You can use expense tracking without it.
Mapping is only needed for financial reports.

### Q2: Can I edit data after uploading?
**A:** Yes. You can:
- Delete GL Provisions
- Delete periods
- Re-upload files (it replaces old data)

### Q3: What if I make a mistake?
**A:** No problem.
- Delete the wrong entry
- Upload the correct file again
- Data gets updated

### Q4: How long does it take each month?
**A:** 
- Setup: 1 hour (first month)
- Recurring: 20 minutes (upload + record provisions + run reports)

### Q5: Can multiple people use it?
**A:** Yes. Just share the file or run on shared computer.
Everyone sees same data.

### Q6: What if I forget something?
**A:** System doesn't force you.
- You can do GL Mapping later
- You can add provisions later
- Just upload what you have

### Q7: Is my data safe?
**A:** Yes.
- Stored locally on your computer
- No cloud = No hacking risk
- Backup the .db file = Full backup

---

## 🚀 **GETTING STARTED CHECKLIST**

```
Week 1:
☐ Prepare trial balance Excel (TB-UK sheet)
☐ Prepare expense schedule Excel
☐ Prepare GL mapping Excel (optional)
☐ Install the system
☐ Create first period
☐ Upload trial balance
☐ Upload expenses
☐ Record provisions (vendor accruals)
☐ View expense pivot

Week 2:
☐ Add GL mapping (if ready)
☐ Calculate final trial balance
☐ View financial reports
☐ Review and approve

Week 3+:
☐ Create new period (next month)
☐ Upload trial balance (new month)
☐ Upload expenses (new month)
☐ Record provisions (payments, accruals)
☐ View reports
☐ Repeat!
```

---

## 📝 **NEXT STEPS**

**Please review this document and:**

1. ✅ Tell me if any step is unclear
2. ✅ Tell me if any logic doesn't match your need
3. ✅ Ask me to explain any part more
4. ✅ Request any changes

**I'll update the document based on your feedback.**

**Once you approve, I'll finalize the complete technical code document.**

---

**What would you like me to clarify or change?** 👍
