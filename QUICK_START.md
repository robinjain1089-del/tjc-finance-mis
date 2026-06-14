# 🚀 TJC FINANCE MIS - QUICK START GUIDE

**Get up and running in 5 minutes!**

---

## ⚡ FASTEST WAY TO START

### Option 1: Windows Users (EASIEST)

1. Navigate to the project folder:
   ```
   C:\Users\robin.jain\OneDrive - Vaibhav Global Limited\Documents\Claude\Projects\TJC Finance MIS\tjc_finance_mis
   ```

2. **Double-click** `START.bat`

3. Wait for the message:
   ```
   🌐 Opening web dashboard...
   📍 Local URL: http://localhost:8501
   ```

4. Browser will open automatically. Done! ✓

---

### Option 2: Command Line (ALL PLATFORMS)

```bash
# Navigate to project folder
cd "C:\Users\robin.jain\OneDrive - Vaibhav Global Limited\Documents\Claude\Projects\TJC Finance MIS\tjc_finance_mis"

# Install dependencies (first time only)
pip install -r requirements.txt

# Initialize database (first time only)
python database.py

# Start application
streamlit run app.py
```

---

## 📝 FIRST TIME SETUP

### Step 1: Install Python (if not already installed)

- Download from: https://www.python.org/downloads/
- **IMPORTANT:** Check "Add Python to PATH" during installation
- Verify: Open Command Prompt, type `python --version`

### Step 2: Install Requirements

```bash
cd tjc_finance_mis
pip install -r requirements.txt
```

Expected output:
```
Successfully installed streamlit pandas numpy openpyxl...
```

### Step 3: Initialize Database

```bash
python database.py
```

Expected output:
```
Database initialized successfully!
```

This creates `tjc_finance_mis.db` in your folder.

---

## 🎯 YOUR FIRST WORKFLOW (5 MINUTES)

### Step 1: Create a Period
1. Open app (http://localhost:8501)
2. Go to **"Period Management"** (left sidebar)
3. Enter:
   - Period Name: `2026-03`
   - Period Date: `31-Mar-2026`
4. Click **"Create Period"**
5. ✓ See green success message

### Step 2: Add GL-MIS Mapping
1. Go to **"GL-MIS Mapping"**
2. Enter:
   - GL Code: `5940010-TJCL-140`
   - GL Name: `Travelling Expenses`
   - MIS Head: `Travel & Transport`
3. Click **"Add Mapping"**
4. ✓ See success message

### Step 3: Import Trial Balance
1. Go to **"Trial Balance Import"**
2. Select Period: `2026-03`
3. Upload your Excel file (TJC_UK_MIS_Mar-26.xlsx)
4. Click **"Import Trial Balance"**
5. ✓ See "X GL accounts imported"

### Step 4: Add a Provision
1. Go to **"GL Provisions"**
2. Select Period: `2026-03`
3. Enter:
   - GL Code: `5940010-TJCL-140`
   - Provision Amount: `5000`
   - Provision Type: `Accrual`
   - Description: `Q1 pending travel bills`
4. Click **"Add Provision"**
5. ✓ See success message

### Step 5: Calculate Final Trial Balance
1. Go to **"Final Trial Balance"**
2. Select Period: `2026-03`
3. Click **"Calculate Final Trial Balance"**
4. ✓ See "Final trial balance calculated!"
5. View the results below
6. Click **"Export to Excel"** if needed

---

## 📊 WHAT YOU'LL SEE

### Dashboard
```
📅 Total Periods: 1
🔄 Latest Period: 2026-03
🔗 GL-MIS Mappings: 1
```

### Final Trial Balance
```
GL Code           | GL Name          | MIS Head         | Raw Closing | Provision | Final Closing
5940010-TJCL-140  | Travelling Exp   | Travel & Transport| 10000.00   | 5000.00   | 15000.00
```

---

## 🔧 TROUBLESHOOTING

### "Python is not installed"
→ Download from https://www.python.org/downloads/
→ **Check "Add Python to PATH"** during installation
→ Restart Command Prompt

### "Module not found: streamlit"
→ Run: `pip install -r requirements.txt`

### "Database locked"
→ Close the app (Ctrl+C)
→ Delete `tjc_finance_mis.db`
→ Run: `python database.py`
→ Start app again: `streamlit run app.py`

### "Port 8501 already in use"
→ Close other Streamlit apps
→ Or run on different port: `streamlit run app.py --server.port 8502`

### "File not found: TB-UK sheet"
→ Ensure Excel file has a sheet named "TB-UK"
→ Check file path is correct

---

## 📁 FILE STRUCTURE

```
tjc_finance_mis/
├── app.py                    ← Main application
├── database.py               ← Database operations
├── requirements.txt          ← Python packages
├── START.bat                 ← Windows startup script
├── tjc_finance_mis.db        ← Database (created after first run)
├── README.md                 ← Full documentation
└── QUICK_START.md            ← This file
```

---

## 💾 YOUR DATA

- **Database:** `tjc_finance_mis.db` (SQLite)
  - Location: `tjc_finance_mis/` folder
  - Size: Small (grows slowly)
  - Backup: Copy this file to backup your data

- **Exports:** Excel files saved in the same folder
  - Automatically named: `Trial_Balance_2026-03.xlsx`

---

## 🌐 ACCESSING FROM OTHER COMPUTERS

Once started, the app runs on:
- **Local:** http://localhost:8501
- **Network:** http://YOUR_IP:8501

To share with team (on same network):
1. Find your IP: Type `ipconfig` in Command Prompt
2. Share URL: `http://192.168.1.100:8501` (replace with your IP)

---

## 🔐 SECURITY NOTE

- ✓ Data stays on your computer (SQLite local)
- ✓ No internet connection needed
- ✓ No external access unless explicitly shared
- ✓ All user actions logged with timestamps

---

## ⏹️ STOPPING THE APPLICATION

1. **In browser:** Just close the tab
2. **In Command Prompt:** Press `Ctrl+C`

All data is saved. No manual save needed.

---

## ✅ NEXT STEPS

1. **Explore the dashboard** - Click around, see all features
2. **Import your March TB** - Use your actual D365 export
3. **Add your mappings** - Set up GL-MIS mappings for your chart
4. **Enter provisions** - Add your adjustments
5. **Check final TB** - Verify calculations match expectations

---

## 📞 SUPPORT

**Any issues?**
- Check README.md for detailed documentation
- Check ROADMAP.md to see what's coming
- Contact: robin.jain@tjc.co.uk

---

## 🎉 YOU'RE READY!

**The TJC Finance MIS Platform is now running on your computer.**

Enjoy! 🚀

---

**Last Updated:** June 13, 2026  
**Version:** 1.0 (Phase 1)
