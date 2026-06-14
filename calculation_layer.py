"""
CALCULATION LAYER - Pure business logic for TJC Finance MIS
===========================================================
This module contains ALL calculation logic.
COMPLETELY SEPARATE from storage (SQLite, SharePoint, etc).

It calls storage_layer functions to get data,
performs calculations, and returns results.

Storage layer can be swapped without touching this module.
"""

from storage_layer import (
    get_trial_balance, get_adjustments, get_gl_mis_mapping,
    insert_final_closing, insert_mis_report,
    get_expense_details, insert_expense_pivot,
    clear_period_data
)
from datetime import datetime
from collections import defaultdict

# ============= CORE CALCULATIONS =============

def calculate_final_closing(period):
    """
    Core Logic:
    Final Closing Balance (per GL) = Raw Trial Balance closing + Adjustment entry

    Input: period (e.g., "2026-03")
    Output: Stores final_closing in database, returns list of results
    """

    # Get raw trial balance for this period
    raw_tb = get_trial_balance(period)

    if not raw_tb:
        print(f"No trial balance found for period {period}")
        return []

    # Get adjustments for this period
    adjustments = get_adjustments(period)
    adj_dict = {adj[2]: adj[3] for adj in adjustments}  # {gl_code: amount}

    results = []

    for row in raw_tb:
        # row format: (id, period, gl_code, gl_name, opening, debit, credit, closing_balance, imported_at)
        row_id, period_val, gl_code, gl_name, opening, debit, credit, closing_balance, imported = row

        raw_closing = closing_balance  # Raw closing from TB
        adjustment = adj_dict.get(gl_code, 0)  # Adjustment amount for this GL (0 if none)
        final = raw_closing + adjustment  # CORE LOGIC

        # Store in database
        insert_final_closing(period, gl_code, raw_closing, adjustment, final)

        results.append({
            'gl_code': gl_code,
            'gl_name': gl_name,
            'raw_closing': raw_closing,
            'adjustment': adjustment,
            'final_closing': final
        })

    return results

def calculate_mis_report(period):
    """
    Logic:
    For each MIS head, sum all Final Closing balances of GLs mapped to it.

    MIS head = GL codes mapped to it
    MIS amount = SUM(final_closing) for those GLs

    Input: period
    Output: Stores mis_report in database, returns list of results
    """

    from storage_layer import get_final_closing

    # Get all final closing balances for this period
    final_closing = get_final_closing(period)

    if not final_closing:
        print(f"No final closing calculated for period {period}")
        return []

    # Get GL → MIS mapping
    mapping = get_gl_mis_mapping()
    gl_to_mis = {m[1]: m[3] for m in mapping}  # {gl_code: mis_head}

    # Group by MIS head
    mis_totals = defaultdict(float)

    for row in final_closing:
        # row format: (id, period, gl_code, raw_closing, adjustment, final_closing, calculated_at)
        row_id, period_val, gl_code, raw_closing, adjustment, final = row

        mis_head = gl_to_mis.get(gl_code)
        if mis_head:
            mis_totals[mis_head] += final
        else:
            # GL has no mapping
            mis_head = f"[UNMAPPED] {gl_code}"
            mis_totals[mis_head] += final

    # Store in database
    results = []
    for mis_head, total in mis_totals.items():
        insert_mis_report(period, mis_head, total)
        results.append({'mis_head': mis_head, 'amount': total})

    return results

# ============= EXPENSE PIVOT CALCULATIONS =============

def build_expense_pivot(period):
    """
    Logic:
    From expense line items (journal entries from D365),
    build pivot: (Account name + Vendor name) × Month

    Cells: Actual booked amount

    Then append provision amounts next to it.

    Input: period (e.g., "2026-03")
    Output: Stores expense_pivot in database
    """

    # Get ALL expense details (we'll filter by date in the logic)
    all_expenses = get_expense_details()

    if not all_expenses:
        print(f"No expense details found")
        return []

    # Filter to period and group by (account_name, vendor_name)
    pivot_data = defaultdict(float)

    for exp in all_expenses:
        # exp format: (id, journal, voucher, date, gl_code, account_name, amount, vendor_name, description, imported_at)
        row_id, journal, voucher, date_str, gl_code, account_name, amount, vendor_name, description, imported = exp

        # Extract month from date (assuming date format YYYY-MM-DD)
        if date_str and len(date_str) >= 7:
            exp_month = date_str[:7]  # "2026-03"
        else:
            continue

        if exp_month == period:
            # Group by (account, vendor)
            key = (account_name, vendor_name)
            pivot_data[key] += amount if amount else 0

    # Store in database
    results = []
    for (account_name, vendor_name), actual_amount in pivot_data.items():
        # Provision amount comes from adjustments table (future Phase 4)
        provision_amount = 0  # TODO: Link to adjustments when available
        variance = actual_amount - provision_amount

        insert_expense_pivot(period, account_name, vendor_name, actual_amount, provision_amount, variance)

        results.append({
            'account_name': account_name,
            'vendor_name': vendor_name,
            'actual': actual_amount,
            'provision': provision_amount,
            'variance': variance
        })

    return results

def flag_unmapped_gls(period):
    """
    Flag: GLs in final closing that don't have a mapping to MIS head.

    Output: Returns list of unmapped GLs with amounts
    """
    from storage_layer import get_final_closing

    final_closing = get_final_closing(period)
    mapping = get_gl_mis_mapping()
    gl_to_mis = {m[1]: m[3] for m in mapping}  # {gl_code: mis_head}

    unmapped = []
    for row in final_closing:
        row_id, period_val, gl_code, raw_closing, adjustment, final = row

        if gl_code not in gl_to_mis:
            unmapped.append({
                'gl_code': gl_code,
                'final_closing': final,
                'status': 'UNMAPPED - Add mapping in GL-MIS table'
            })

    return unmapped

# ============= RECALCULATION WORKFLOW =============

def recalculate_period(period):
    """
    Master workflow to recalculate everything for a period.

    1. Clear all calculated data for the period
    2. Calculate final closing (raw TB + adjustments)
    3. Calculate MIS report (GL → MIS aggregation)
    4. Build expense pivot
    5. Flag unmapped GLs

    Call this after:
    - Importing new trial balance
    - Entering adjustments
    """

    print(f"\n--- Recalculating period {period} ---")

    # Clear existing calculated data
    clear_period_data(period)

    # Step 1: Final Closing
    print(f"Calculating final closing balances...")
    final_results = calculate_final_closing(period)
    print(f"  ✓ {len(final_results)} GL accounts processed")

    # Step 2: MIS Report
    print(f"Calculating MIS report...")
    mis_results = calculate_mis_report(period)
    print(f"  ✓ {len(mis_results)} MIS heads calculated")

    # Step 3: Expense Pivot
    print(f"Building expense pivot...")
    pivot_results = build_expense_pivot(period)
    print(f"  ✓ {len(pivot_results)} Account+Vendor combinations")

    # Step 4: Unmapped GLs
    print(f"Checking for unmapped GLs...")
    unmapped = flag_unmapped_gls(period)
    if unmapped:
        print(f"  ⚠ {len(unmapped)} unmapped GLs found:")
        for u in unmapped:
            print(f"    - {u['gl_code']}: {u['final_closing']}")
    else:
        print(f"  ✓ All GLs mapped")

    print(f"--- Period {period} recalculation complete ---\n")

    return {
        'final_closing': final_results,
        'mis_report': mis_results,
        'expense_pivot': pivot_results,
        'unmapped_gls': unmapped
    }

if __name__ == '__main__':
    # Example: recalculate a period
    # recalculate_period("2026-03")
    print("Calculation layer loaded successfully")
