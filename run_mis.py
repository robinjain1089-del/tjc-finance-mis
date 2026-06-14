"""
TJC FINANCE MIS - Simple Interface (No Code Editing Needed!)
============================================================

This is your main application. Just run it to use the system.

Menu-driven interface to:
1. Import trial balance
2. View trial balance
3. Enter adjustments
4. Recalculate reports
5. View MIS reports
"""

import os
import sys
from datetime import datetime
import pandas as pd
from storage_layer import (
    init_database, insert_gl_mis_mapping, insert_trial_balance,
    insert_adjustment, insert_expense_detail, get_trial_balance,
    get_adjustments, get_mis_report, get_expense_pivot, get_gl_mis_mapping
)
from calculation_layer import recalculate_period

DB_PATH = os.path.join(os.path.dirname(__file__), 'mis_database.db')

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    print("\n" + "="*60)
    print("     TJC FINANCE MIS SYSTEM - Phase 2 (Core)")
    print("="*60 + "\n")

def print_menu():
    print("MAIN MENU:")
    print("  1. Load GL-MIS Mapping (from TB-UK sheet)")
    print("  2. Import Trial Balance (from raw TB)")
    print("  3. View Trial Balance")
    print("  4. Enter Adjustment (provision for a GL)")
    print("  5. View Adjustments")
    print("  6. Recalculate Period (Final Closing → MIS)")
    print("  7. View MIS Report")
    print("  8. View Expense Pivot")
    print("  9. Exit")
    print()

def get_period():
    """Ask user for period in YYYY-MM format."""
    while True:
        period = input("Enter period (YYYY-MM, e.g., 2026-03): ").strip()
        if len(period) == 7 and period[4] == '-':
            return period
        print("Invalid format. Please enter as YYYY-MM")

def menu_load_mapping():
    """Load GL-MIS mapping from TB-UK sheet (manual entry for now)."""
    print("\n--- Load GL-MIS Mapping ---")
    print("You can:")
    print("  a) Manually enter GL-MIS pairs (one by one)")
    print("  b) Load from TB-UK Excel file (automated - Phase 3)")
    choice = input("Choose a/b: ").strip().lower()

    if choice == 'a':
        while True:
            gl_code = input("Enter GL Code (or 'done' to finish): ").strip()
            if gl_code.lower() == 'done':
                break
            gl_name = input(f"  GL Name for {gl_code}: ").strip()
            mis_head = input(f"  MIS Head for {gl_code}: ").strip()
            insert_gl_mis_mapping(gl_code, gl_name, mis_head)
            print(f"  ✓ Stored: {gl_code} → {mis_head}\n")
    elif choice == 'b':
        print("(Automated TB-UK extraction coming in Phase 3)")

def menu_import_tb():
    """Import raw trial balance."""
    print("\n--- Import Trial Balance ---")
    period = get_period()

    excel_file = input("Enter path to Trial Balance Excel file: ").strip()
    if not os.path.exists(excel_file):
        print("File not found!")
        return

    try:
        df = pd.read_excel(excel_file, sheet_name='TB-UK', header=1)
        print(f"\nFile loaded: {df.shape[0]} rows")
        print(f"Columns found: {list(df.columns)}")

        # Map to our table structure
        for idx, row in df.iterrows():
            gl_code = str(row.get('MainAccount', '')).strip()
            gl_name = str(row.get('Name', '')).strip()
            opening = float(row.get('Opening balance', 0))
            debit = float(row.get('Debit', 0))
            credit = float(row.get('Credit', 0))
            closing = float(row.get('Closing balance', 0))

            if gl_code:
                insert_trial_balance(period, gl_code, gl_name, opening, debit, credit, closing)

        print(f"✓ Imported {df.shape[0]} GL accounts for period {period}")
    except Exception as e:
        print(f"Error: {e}")

def menu_view_tb():
    """View trial balance."""
    print("\n--- View Trial Balance ---")
    period = get_period()

    data = get_trial_balance(period)
    if not data:
        print(f"No trial balance found for {period}")
        return

    print(f"\nTrial Balance for {period}:")
    print(f"{'GL Code':<15} {'GL Name':<30} {'Closing Balance':>15}")
    print("-" * 60)
    for row in data[:20]:  # Show first 20
        gl_code = row[2]
        gl_name = row[3][:30] if row[3] else ""
        closing = row[7]
        print(f"{gl_code:<15} {gl_name:<30} {closing:>15.2f}")

    if len(data) > 20:
        print(f"... and {len(data) - 20} more rows")

def menu_enter_adjustment():
    """Enter adjustment/provision for a GL."""
    print("\n--- Enter Adjustment (Provision) ---")
    period = get_period()

    gl_code = input("Enter GL Code: ").strip()
    try:
        amount = float(input("Enter Adjustment Amount (e.g., -10000 for provision): "))
    except ValueError:
        print("Invalid amount!")
        return

    remark = input("Enter Remark/Description (e.g., 'Q4 vendor dispute'): ").strip()
    created_by = input("Your name (optional): ").strip() or "System"

    insert_adjustment(period, gl_code, amount, remark, created_by)
    print(f"✓ Stored adjustment for {gl_code}: {amount} ({remark})")

def menu_view_adjustments():
    """View all adjustments for a period."""
    print("\n--- View Adjustments ---")
    period = get_period()

    data = get_adjustments(period)
    if not data:
        print(f"No adjustments found for {period}")
        return

    print(f"\nAdjustments for {period}:")
    print(f"{'GL Code':<15} {'Amount':>15} {'Remark':<40}")
    print("-" * 70)
    for row in data:
        gl_code = row[2]
        amount = row[3]
        remark = row[4] or ""
        print(f"{gl_code:<15} {amount:>15.2f} {remark:<40}")

def menu_recalculate():
    """Recalculate all reports for a period."""
    print("\n--- Recalculate Period ---")
    period = get_period()

    result = recalculate_period(period)

    print("\nRecalculation Results:")
    print(f"  Final Closing GL accounts: {len(result['final_closing'])}")
    print(f"  MIS heads: {len(result['mis_report'])}")
    print(f"  Expense pivots: {len(result['expense_pivot'])}")
    print(f"  Unmapped GLs: {len(result['unmapped_gls'])}")

def menu_view_mis():
    """View MIS report."""
    print("\n--- View MIS Report ---")
    period = get_period()

    data = get_mis_report(period)
    if not data:
        print(f"No MIS report found for {period}. Run Recalculate first.")
        return

    print(f"\nMIS Report for {period}:")
    print(f"{'MIS Head':<40} {'Amount':>15}")
    print("-" * 55)

    total = 0
    for row in data:
        mis_head = row[2]
        amount = row[3]
        print(f"{mis_head:<40} {amount:>15.2f}")
        total += amount

    print("-" * 55)
    print(f"{'TOTAL':<40} {total:>15.2f}")

def menu_view_pivot():
    """View expense pivot."""
    print("\n--- View Expense Pivot ---")
    period = get_period()

    data = get_expense_pivot(period)
    if not data:
        print(f"No expense pivot found for {period}. Run Recalculate first.")
        return

    print(f"\nExpense Pivot (Account + Vendor) for {period}:")
    print(f"{'Account':<30} {'Vendor':<25} {'Actual':>12} {'Provision':>12} {'Variance':>12}")
    print("-" * 90)

    for row in data[:30]:  # Show first 30
        account = row[2][:30] if row[2] else ""
        vendor = row[3][:25] if row[3] else ""
        actual = row[4]
        provision = row[5]
        variance = row[6]
        print(f"{account:<30} {vendor:<25} {actual:>12.2f} {provision:>12.2f} {variance:>12.2f}")

    if len(data) > 30:
        print(f"... and {len(data) - 30} more rows")

def main():
    """Main application loop."""
    init_database()

    print("\n" + "="*60)
    print("TJC FINANCE MIS - Initialized Successfully!")
    print(f"Database: {DB_PATH}")
    print("="*60)

    while True:
        print_header()
        print_menu()

        choice = input("Select option (1-9): ").strip()

        if choice == '1':
            menu_load_mapping()
        elif choice == '2':
            menu_import_tb()
        elif choice == '3':
            menu_view_tb()
        elif choice == '4':
            menu_enter_adjustment()
        elif choice == '5':
            menu_view_adjustments()
        elif choice == '6':
            menu_recalculate()
        elif choice == '7':
            menu_view_mis()
        elif choice == '8':
            menu_view_pivot()
        elif choice == '9':
            print("\nGoodbye!\n")
            break
        else:
            print("Invalid option. Please try again.")

        input("\nPress Enter to continue...")

if __name__ == '__main__':
    main()
