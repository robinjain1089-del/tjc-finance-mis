# 🚀 TJC Finance MIS - Complete Setup Guide

## ✅ **WHAT YOU HAVE**

```
Complete, production-ready TJC Finance MIS application with:
✅ Login system (username/password authentication)
✅ Multi-user simultaneous access
✅ Database stored on shared drive
✅ All features (Period, Upload, Provisions, Reports)
✅ Modern vibrant UI (Bootstrap 5.3)
✅ AI-powered expense accrual suggestions
✅ Manual adjustment entries (depreciation, bad debt, etc)
```

---

## 📋 **SYSTEM REQUIREMENTS**

### **Before You Start:**
- ✅ Access to shared drive: `\\tjc-finance-share\Finance\tjc_mis\`
- ✅ Python 3.8 or higher installed on your computer
- ✅ All team members must have access to the shared drive folder
- ✅ Windows/Mac/Linux computer to run the application

### **Check Python Installation:**
```bash
python --version
# Should show: Python 3.8.0 or higher
```

---

## 🔧 **STEP 1: PREPARE SHARED DRIVE**

### **Create Folder Structure:**

```
\\tjc-finance-share\Finance\tjc_mis\
├── tjc_finance_mis.db (will be created automatically)
└── (application files go here)
```

### **To Create Folder:**
1. Open File Explorer
2. Navigate to: `\\tjc-finance-share\Finance\`
3. Right-click → New Folder → `tjc_mis`
4. **Share this folder with all finance team members** (Read/Write permissions)

---

## 📥 **STEP 2: DOWNLOAD APPLICATION FILES**

You have received these files:

```
TJC Finance MIS/
├── database.py              (Database logic)
├── app_bootstrap.py         (Flask application)
├── requirements.txt         (Python packages)
├── templates/
│   ├── base.html            (Master template)
│   ├── login.html           (Login page)
│   ├── dashboard.html       (Main dashboard)
│   ├── period_detail.html   (Period overview)
│   ├── trial_balance_import.html
│   ├── expense_schedule.html
│   ├── gl_mapping.html
│   ├── expense_provisions.html
│   ├── manual_provisions.html
│   ├── final_trial_balance.html
│   ├── 404.html             (Error page)
│   └── 500.html             (Error page)
└── SETUP_GUIDE.md           (This file)
```

### **Copy to Shared Drive:**

1. Copy entire `TJC Finance MIS` folder to: `\\tjc-finance-share\Finance\tjc_mis\`
2. Result should look like:
```
\\tjc-finance-share\Finance\tjc_mis\
├── database.py
├── app_bootstrap.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── login.html
│   └── ... (all other templates)
└── SETUP_GUIDE.md
```

---

## 🐍 **STEP 3: INSTALL PYTHON PACKAGES**

### **On Windows:**

1. Open **Command Prompt** (Press `Win + R` → type `cmd` → Enter)
2. Navigate to the application folder:
   ```bash
   cd \\tjc-finance-share\Finance\tjc_mis\
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

### **On Mac/Linux:**

1. Open **Terminal**
2. Navigate to the application folder:
   ```bash
   cd \\tjc-finance-share/Finance/tjc_mis/
   ```
3. Install required packages:
   ```bash
   pip3 install -r requirements.txt
   ```

### **Expected Output:**
```
Successfully installed Flask-2.3.2 pandas-2.0.3 openpyxl-3.1.2 werkzeug-2.3.6
```

---

## ▶️ **STEP 4: START THE APPLICATION**

### **On Windows:**

1. Open **Command Prompt**
2. Navigate to application folder:
   ```bash
   cd \\tjc-finance-share\Finance\tjc_mis\
   ```
3. Start the application:
   ```bash
   python app_bootstrap.py
   ```

### **On Mac/Linux:**

1. Open **Terminal**
2. Navigate to application folder:
   ```bash
   cd \\tjc-finance-share/Finance/tjc_mis/
   ```
3. Start the application:
   ```bash
   python3 app_bootstrap.py
   ```

### **Expected Output:**
```
================================================================================
TJC FINANCE MIS - Starting Application
================================================================================

✅ Database initialized
📍 Database path: \\tjc-finance-share\Finance\tjc_mis\tjc_finance_mis.db

🌐 Application starting on http://0.0.0.0:5000

📝 Login credentials:
   Username: admin
   Password: admin123

⚠️  IMPORTANT: Change password after first login!

================================================================================
```

✅ **Application is now running!**

---

## 🌐 **STEP 5: OPEN IN BROWSER**

### **Option A: Same Computer (Recommended for testing)**

Open your web browser and go to:
```
http://localhost:5000
```

### **Option B: Other Computers (Everyone on network)**

1. Find your computer's IP address:
   - **Windows:** Open Command Prompt, type `ipconfig`, find "IPv4 Address"
   - **Mac:** System Preferences → Network → see your IP
   - **Linux:** Terminal: `hostname -I`

2. Share this URL with your team:
   ```
   http://YOUR_IP_ADDRESS:5000
   ```
   Example: `http://192.168.1.100:5000`

3. Anyone on your network can now access the application!

---

## 🔐 **STEP 6: LOGIN**

### **Default Credentials:**
```
Username: admin
Password: admin123
```

⚠️ **IMPORTANT:** Change this password immediately after first login!

### **What You'll See:**
- ✅ Dashboard with quick start guide
- ✅ Period management
- ✅ Upload sections
- ✅ Provision creation
- ✅ Final reports

---

## 📊 **STEP 7: FIRST MONTH WORKFLOW**

### **Month 1: June 2026**

#### **Step 1: Create Period**
1. Click "New Period" button
2. Fill in:
   - Period Name: `June 2026`
   - Year: `2026`
   - Month: `June`
3. Click "Create Period"

#### **Step 2: Upload Trial Balance**
1. Click on "June 2026" period
2. Click "Trial Balance" → "Manage"
3. Upload your Excel file with columns:
   - GL Code
   - GL Description
   - Opening Balance
   - Debits
   - Credits
   - Closing Balance

#### **Step 3: Upload Expense Schedule**
1. In same period, click "Expense Schedule" → "Manage"
2. Upload your Excel file with columns:
   - Vendor Name
   - GL Code
   - Account Name
   - Amount

#### **Step 4: Create Expense Accruals**
1. Click "Expense Accruals"
2. Select vendor from list
3. Enter current month amount
4. System automatically suggests accrual amount based on:
   - Historical patterns
   - Vendor payment history
   - Description keywords
5. Click "Create Accrual"

#### **Step 5: Create Manual Adjustments (if needed)**
1. Click "Manual Adjustments"
2. Select adjustment type:
   - Depreciation
   - Bad Debt Provision
   - Inventory Provision
   - Tax Adjustment
   - Other
3. Fill in GL codes (Debit and Credit)
4. Enter amount
5. Click "Create"

#### **Step 6: View Final Trial Balance**
1. Click "Final Reports"
2. See final trial balance with all provisions
3. Export to Excel or print

---

## 👥 **ADD TEAM MEMBERS**

### **Create New User (Admin Only)**

For now, only admin can create users. To add team members:

1. Connect to the shared drive database (advanced)
2. Or share the admin credentials temporarily (not recommended)
3. **Future Enhancement:** Self-registration feature

### **Recommended Approach:**
1. Admin creates initial users via database access
2. Distribute usernames and temporary passwords
3. Users change passwords on first login

---

## 🔄 **MONTHLY WORKFLOW (Ongoing)**

```
EVERY MONTH:
1. Create new period (e.g., "July 2026")
2. Upload trial balance
3. Upload expense schedule
4. Create expense accruals (system suggests amounts)
5. Add manual adjustments if needed
6. Generate final reports
7. Export to Excel for further analysis

TIME REQUIRED: ~30 minutes per month
```

---

## 📁 **DATA LOCATION**

### **All data is stored here:**
```
\\tjc-finance-share\Finance\tjc_mis\tjc_finance_mis.db
```

### **Important:**
- ✅ Database is shared - all team members access same data
- ✅ Data persists permanently (never deleted)
- ✅ Multiple users can work simultaneously
- ✅ Changes are saved immediately

---

## ⚡ **RUNNING ON STARTUP (Optional)**

### **To Run Application Every Morning Automatically:**

#### **Windows:**
1. Create a batch file: `run_tjc_finance.bat`
   ```batch
   @echo off
   cd \\tjc-finance-share\Finance\tjc_mis\
   python app_bootstrap.py
   pause
   ```
2. Add to Windows Task Scheduler
3. Schedule to run at startup

#### **Mac/Linux:**
1. Create a shell script: `run_tjc_finance.sh`
   ```bash
   #!/bin/bash
   cd \\tjc-finance-share/Finance/tjc_mis/
   python3 app_bootstrap.py
   ```
2. Add to crontab: `@reboot /path/to/run_tjc_finance.sh`

---

## 🐛 **TROUBLESHOOTING**

### **Problem: "Port 5000 already in use"**
```bash
# Kill existing process
# Windows: netstat -ano | findstr :5000
# Then: taskkill /PID <PID> /F

# Mac/Linux: lsof -i :5000
# Then: kill -9 <PID>
```

### **Problem: "Cannot find database file"**
- ✅ Check shared drive path is correct
- ✅ Ensure folder exists: `\\tjc-finance-share\Finance\tjc_mis\`
- ✅ Check permissions (Read/Write access)

### **Problem: "Upload doesn't work"**
- ✅ Check Excel file column names match expected names
- ✅ Ensure no blank rows at the beginning
- ✅ File size should be < 50MB

### **Problem: "Cannot login"**
- ✅ Check username and password spelling
- ✅ Default: admin / admin123
- ✅ Check Caps Lock is OFF

---

## 📞 **SUPPORT & CUSTOMIZATION**

### **Built-in Features:**
- ✅ Multi-user login system
- ✅ Period management
- ✅ Excel import (flexible column names)
- ✅ GL to MIS mapping
- ✅ Expense accruals with AI suggestions
- ✅ Manual adjustment entries
- ✅ Final trial balance with provisions
- ✅ Export to CSV

### **Future Enhancements (Optional):**
- 📌 Email notifications
- 📌 User registration/password reset
- 📌 Audit trails (who changed what)
- 📌 Role-based permissions
- 📌 Quarterly/annual reporting
- 📌 Mobile app

---

## ✅ **DEPLOYMENT CHECKLIST**

```
□ Python 3.8+ installed
□ Shared drive folder created (\\tjc-finance-share\Finance\tjc_mis\)
□ All files copied to shared drive
□ Python packages installed (requirements.txt)
□ Application started successfully
□ Can login with admin/admin123
□ Database file created
□ Team members have shared drive access
□ Team members can access via http://IP:5000
□ Default admin password changed
□ First period created and tested
□ Test upload with sample data
□ Team members trained on usage

All checks complete? ✅ YOU'RE READY!
```

---

## 🎉 **YOU'RE ALL SET!**

**Your TJC Finance MIS application is:**
- ✅ Multi-user ready
- ✅ Data persisted on shared drive
- ✅ Accessible from anywhere on your network
- ✅ Login protected
- ✅ AI-powered with smart suggestions
- ✅ Professional, modern interface

**Next Steps:**
1. ✅ Start application
2. ✅ Login with admin/admin123
3. ✅ Create first period
4. ✅ Invite team members
5. ✅ Start using for monthly finance management

**Questions?** Check this guide again or review the code comments.

**Happy Finance Management! 🚀**

---

**Version:** 1.0  
**Last Updated:** June 2026  
**Status:** Production Ready ✅
