# TJC FINANCE MIS PLATFORM - Phase 1
## Professional Web-Based Financial Management System

---

## 📋 Overview

**TJC Finance MIS Platform** is a comprehensive financial management system built specifically for TJC's finance team. It provides a professional, enterprise-grade interface for managing trial balances, GL-MIS mappings, and financial provisions.

**Version:** 1.0 (Phase 1)  
**Status:** Production Ready  
**Platform:** Web-Based (Streamlit + SQLite)

---

## ✨ Phase 1 Features

### 1. **Dashboard**
- Quick overview of periods and GL-MIS mappings
- System statistics and key metrics
- Recent period listing

### 2. **Period Management**
- Create new financial periods (months)
- Manage period dates
- Track all active periods

### 3. **GL-MIS Mapping**
- Add GL code to MIS head mappings
- Bulk import mappings from Excel
- Manage chart of accounts

### 4. **Trial Balance Import**
- Import YTD trial balance from D365
- Flexible Excel file support
- Data validation and preview

### 5. **GL Provisions**
- Add GL-level provisions (accruals, allowances, reserves)
- Track provision amounts and reasons
- User attribution for audit trail

### 6. **Final Trial Balance**
- Auto-calculate final closing = raw closing + provisions
- View GL-wise and MIS-wise summaries
- Export to Excel

### 7. **MIS Summary**
- Summarize by MIS head
- Compare raw, provision, and final totals
- Visual charts and analytics

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Excel files from D365 (TB-UK sheet)

### Step 1: Install Dependencies

```bash
cd tjc_finance_mis
pip install -r requirements.txt
```

### Step 2: Initialize Database

```bash
python database.py
```

This creates the SQLite database with all required tables.

### Step 3: Run the Application

```bash
streamlit run app.py
```

The web dashboard will open in your browser at: `http://localhost:8501`

---

## 📖 User Guide

### Getting Started

1. **Open Dashboard** - See system overview
2. **Create Period** - Add a new month (e.g., "2026-03")
3. **Add GL-MIS Mappings** - Map GL codes to MIS heads
4. **Import Trial Balance** - Upload YTD TB from D365
5. **Add Provisions** - Enter adjustments/accruals by GL
6. **Calculate Final TB** - Click to compute final closing
7. **View Results** - See final trial balance with provisions

### Workflow Example (March 2026)

**Step 1: Create Period**
- Go to "Period Management"
- Enter: "2026-03", Date: "31-Mar-2026"
- Click "Create Period"

**Step 2: Upload Trial Balance**
- Go to "Trial Balance Import"
- Select Period: "2026-03"
- Upload Excel file (TB-UK sheet)
- Preview and confirm import

**Step 3: Add Provisions**
- Go to "GL Provisions"
- Select Period: "2026-03"
- For each GL needing adjustment:
  - Enter GL Code
  - Enter Provision Amount
  - Select Type (Accrual/Allowance/Reserve)
  - Add Description
  - Click "Add Provision"

**Step 4: Calculate Final Trial Balance**
- Go to "Final Trial Balance"
- Click "Calculate Final Trial Balance"
- Verify calculations
- Export to Excel if needed

---

## 💾 Database Structure

### Tables

1. **periods** - Financial periods (months)
2. **gl_mis_mapping** - GL code to MIS head mappings
3. **trial_balance_raw** - Raw imported trial balance
4. **gl_provisions** - GL-level adjustments
5. **trial_balance_final** - Calculated final TB with provisions
6. **expense_schedule** - Vendor-wise expense data (Phase 2)
7. **expense_provisions** - Vendor-wise adjustments (Phase 2)
8. **users** - Team members (Multi-user support)

---

## 📊 Calculation Logic

### Final Closing Balance Formula

```
Final Closing Balance = Raw Closing Balance + Sum of Provisions
```

Where:
- **Raw Closing Balance** = Closing Balance from D365 TB
- **Provisions** = All GL-level adjustments for that GL code

### MIS Summary Formula

```
MIS Total = Sum of Final Closing Balances for all GLs in that MIS head
```

---

## 🔒 Data Security

- ✓ SQLite database (local, no network)
- ✓ User attribution for audit trails
- ✓ Period-wise data segregation
- ✓ No external API calls

---

## 📈 Phase 2 (Coming Soon)

- Expense Schedule Import & Pivots
- Vendor-wise Provision Alignment
- Month-over-Month Comparison
- Expense Provisioning Tool

---

## 📈 Phase 3 (Planned)

- Financial Statements (P&L, Balance Sheet, Cash Flow)
- Financial Ratios & KPIs
- Executive Dashboard
- Advanced Reporting

---

## 🆘 Troubleshooting

### Issue: "No periods found"
**Solution:** Create a period first in "Period Management"

### Issue: "Trial Balance import fails"
**Solution:** Ensure Excel file has "TB-UK" sheet with correct column headers

### Issue: "Streamlit not found"
**Solution:** Run `pip install -r requirements.txt` again

### Issue: Database locked
**Solution:** Restart the application

---

## 📞 Support

**Contact:** Robin Jain  
**Email:** robin.jain@tjc.co.uk

---

## 📝 Version History

**v1.0 (Phase 1)** - Jun 2026
- Dashboard
- Period Management
- GL-MIS Mapping
- Trial Balance Import
- GL Provisions
- Final Trial Balance Calculation

---

## ⚖️ License

**TJC Finance MIS Platform** is proprietary software for TJC Limited. All rights reserved.

---

## 🎯 Next Steps

1. Install and run the application
2. Create your first period
3. Import trial balance
4. Add GL-MIS mappings
5. Enter provisions
6. View final trial balance

**Feedback & feature requests welcome!**
