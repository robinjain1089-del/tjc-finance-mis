"""
TJC Finance MIS - Phase 3
Financial Statements & Analytics Reporting
"""

import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect("tjc_finance_mis.db")
    conn.row_factory = sqlite3.Row
    return conn

# ==================== FINANCIAL STATEMENTS ====================

def generate_income_statement(period_id, prev_period_id=None):
    """
    Generate Income Statement (P&L)
    Revenue - COGS = Gross Profit
    Gross Profit - Operating Expenses = Operating Income
    Operating Income +/- Other Items = Net Income
    """
    try:
        conn = get_connection()

        # Get final TB data
        df_current = pd.read_sql_query('''
            SELECT gl_code, gl_name, mis_head, final_closing_balance as amount
            FROM trial_balance_final
            WHERE period_id = ?
        ''', conn, params=(period_id,))

        if prev_period_id:
            df_previous = pd.read_sql_query('''
                SELECT gl_code, gl_name, mis_head, final_closing_balance as amount
                FROM trial_balance_final
                WHERE period_id = ?
            ''', conn, params=(prev_period_id,))
        else:
            df_previous = None

        conn.close()

        # P&L Structure mapping (simplified)
        pl_structure = {
            'Revenue': ['Sales', 'Service Revenue', 'Other Income'],
            'Cost of Goods Sold': ['COGS', 'Cost of Sales'],
            'Operating Expenses': [
                'Salaries & Wages',
                'Office Expenses',
                'Travel & Transport',
                'Repairs & Maintenance',
                'Utilities',
                'Marketing Expenses',
                'Administrative Expenses'
            ],
            'Other Items': ['Finance Cost', 'Other Expense', 'Other Income']
        }

        # Build P&L
        pl_data = []

        # Revenue
        revenue_amount = df_current[df_current['mis_head'].isin(pl_structure['Revenue'])]['amount'].sum()
        pl_data.append({
            'Line Item': 'Total Revenue',
            'Current': revenue_amount,
            'Previous': None,
            'Variance': None,
            'Category': 'Revenue',
            'Level': 1
        })

        # COGS
        cogs_amount = df_current[df_current['mis_head'].isin(pl_structure['Cost of Goods Sold'])]['amount'].sum()
        pl_data.append({
            'Line Item': 'Cost of Goods Sold',
            'Current': -abs(cogs_amount),
            'Previous': None,
            'Variance': None,
            'Category': 'COGS',
            'Level': 1
        })

        # Gross Profit
        gross_profit = revenue_amount - abs(cogs_amount)
        pl_data.append({
            'Line Item': 'Gross Profit',
            'Current': gross_profit,
            'Previous': None,
            'Variance': None,
            'Category': 'Gross Profit',
            'Level': 1
        })

        # Operating Expenses
        opex_amount = df_current[df_current['mis_head'].isin(pl_structure['Operating Expenses'])]['amount'].sum()
        pl_data.append({
            'Line Item': 'Total Operating Expenses',
            'Current': -abs(opex_amount),
            'Previous': None,
            'Variance': None,
            'Category': 'OpEx',
            'Level': 1
        })

        # Operating Income
        operating_income = gross_profit - abs(opex_amount)
        pl_data.append({
            'Line Item': 'Operating Income (EBIT)',
            'Current': operating_income,
            'Previous': None,
            'Variance': None,
            'Category': 'EBIT',
            'Level': 1
        })

        # Other Items
        other_amount = df_current[df_current['mis_head'].isin(pl_structure['Other Items'])]['amount'].sum()
        pl_data.append({
            'Line Item': 'Other Items',
            'Current': other_amount,
            'Previous': None,
            'Variance': None,
            'Category': 'Other',
            'Level': 1
        })

        # Net Income
        net_income = operating_income + other_amount
        pl_data.append({
            'Line Item': 'Net Income',
            'Current': net_income,
            'Previous': None,
            'Variance': None,
            'Category': 'Net Income',
            'Level': 0  # Highlight
        })

        df_pl = pd.DataFrame(pl_data)
        return df_pl

    except Exception as e:
        print(f"Error generating P&L: {e}")
        return None

def generate_balance_sheet(period_id):
    """
    Generate Balance Sheet
    Assets = Liabilities + Equity
    """
    try:
        conn = get_connection()

        df_current = pd.read_sql_query('''
            SELECT gl_code, gl_name, mis_head, final_closing_balance as amount
            FROM trial_balance_final
            WHERE period_id = ?
        ''', conn, params=(period_id,))

        conn.close()

        # BS Structure mapping
        bs_structure = {
            'Current Assets': ['Cash', 'Receivables', 'Inventory', 'Current Assets'],
            'Non-Current Assets': ['Fixed Assets', 'Intangible Assets', 'Long-term Assets'],
            'Current Liabilities': ['Payables', 'Short-term Debt', 'Accruals', 'Current Liabilities'],
            'Non-Current Liabilities': ['Long-term Debt', 'Deferred Tax'],
            'Equity': ['Share Capital', 'Retained Earnings', 'Reserves']
        }

        bs_data = []

        # ASSETS
        bs_data.append({
            'Line Item': 'ASSETS',
            'Amount': None,
            'Type': 'Header',
            'Level': 0
        })

        # Current Assets
        ca = df_current[df_current['mis_head'].isin(bs_structure['Current Assets'])]['amount'].sum()
        bs_data.append({
            'Line Item': 'Current Assets',
            'Amount': ca,
            'Type': 'Current Assets',
            'Level': 1
        })

        # Non-Current Assets
        nca = df_current[df_current['mis_head'].isin(bs_structure['Non-Current Assets'])]['amount'].sum()
        bs_data.append({
            'Line Item': 'Non-Current Assets',
            'Amount': nca,
            'Type': 'Non-Current Assets',
            'Level': 1
        })

        total_assets = ca + nca
        bs_data.append({
            'Line Item': 'TOTAL ASSETS',
            'Amount': total_assets,
            'Type': 'Total',
            'Level': 0
        })

        # LIABILITIES & EQUITY
        bs_data.append({
            'Line Item': 'LIABILITIES & EQUITY',
            'Amount': None,
            'Type': 'Header',
            'Level': 0
        })

        # Current Liabilities
        cl = abs(df_current[df_current['mis_head'].isin(bs_structure['Current Liabilities'])]['amount'].sum())
        bs_data.append({
            'Line Item': 'Current Liabilities',
            'Amount': cl,
            'Type': 'Current Liabilities',
            'Level': 1
        })

        # Non-Current Liabilities
        ncl = abs(df_current[df_current['mis_head'].isin(bs_structure['Non-Current Liabilities'])]['amount'].sum())
        bs_data.append({
            'Line Item': 'Non-Current Liabilities',
            'Amount': ncl,
            'Type': 'Non-Current Liabilities',
            'Level': 1
        })

        total_liabilities = cl + ncl

        # Equity
        eq = df_current[df_current['mis_head'].isin(bs_structure['Equity'])]['amount'].sum()
        bs_data.append({
            'Line Item': 'Total Equity',
            'Amount': eq,
            'Type': 'Equity',
            'Level': 1
        })

        total_liab_equity = total_liabilities + eq
        bs_data.append({
            'Line Item': 'TOTAL LIABILITIES & EQUITY',
            'Amount': total_liab_equity,
            'Type': 'Total',
            'Level': 0
        })

        # Balance Check
        bs_data.append({
            'Line Item': f'Balance Check (Assets - L&E): {total_assets - total_liab_equity}',
            'Amount': total_assets - total_liab_equity,
            'Type': 'Check',
            'Level': 2
        })

        df_bs = pd.DataFrame(bs_data)
        return df_bs

    except Exception as e:
        print(f"Error generating Balance Sheet: {e}")
        return None

# ==================== FINANCIAL RATIOS ====================

def calculate_financial_ratios(period_id, prev_period_id=None):
    """Calculate key financial ratios"""
    try:
        conn = get_connection()

        df_current = pd.read_sql_query('''
            SELECT gl_code, mis_head, final_closing_balance as amount
            FROM trial_balance_final
            WHERE period_id = ?
        ''', conn, params=(period_id,))

        conn.close()

        # Key values from TB
        total_assets = df_current['amount'].sum()
        revenue = df_current[df_current['mis_head'].isin(['Sales', 'Service Revenue'])]['amount'].sum()
        cogs = abs(df_current[df_current['mis_head'].isin(['COGS', 'Cost of Sales'])]['amount'].sum())
        opex = abs(df_current[df_current['mis_head'].isin(['Office Expenses', 'Salaries'])]['amount'].sum())

        current_assets = df_current[df_current['mis_head'].isin(['Cash', 'Receivables', 'Inventory'])]['amount'].sum()
        current_liab = abs(df_current[df_current['mis_head'].isin(['Payables', 'Accruals'])]['amount'].sum())
        total_liab = abs(df_current[df_current['amount'] < 0]['amount'].sum())
        equity = df_current[df_current['mis_head'].isin(['Share Capital', 'Retained Earnings'])]['amount'].sum()
        net_income = revenue - cogs - opex

        ratios = []

        # LIQUIDITY RATIOS
        if current_liab != 0:
            current_ratio = current_assets / current_liab
        else:
            current_ratio = 0

        ratios.append({
            'Category': 'Liquidity',
            'Ratio': 'Current Ratio',
            'Formula': 'Current Assets / Current Liabilities',
            'Value': current_ratio,
            'Benchmark': '1.5 - 2.0',
            'Interpretation': 'How many times can company cover short-term obligations'
        })

        # PROFITABILITY RATIOS
        if revenue != 0:
            net_margin = (net_income / revenue) * 100
            gross_margin = ((revenue - cogs) / revenue) * 100
        else:
            net_margin = 0
            gross_margin = 0

        ratios.append({
            'Category': 'Profitability',
            'Ratio': 'Net Profit Margin',
            'Formula': '(Net Income / Revenue) × 100',
            'Value': net_margin,
            'Benchmark': '10 - 20%',
            'Interpretation': 'How much profit from each rupee of revenue'
        })

        ratios.append({
            'Category': 'Profitability',
            'Ratio': 'Gross Profit Margin',
            'Formula': '((Revenue - COGS) / Revenue) × 100',
            'Value': gross_margin,
            'Benchmark': '30 - 50%',
            'Interpretation': 'Efficiency of production/service delivery'
        })

        # EFFICIENCY RATIOS
        if total_assets != 0:
            asset_turnover = revenue / total_assets
            roa = (net_income / total_assets) * 100
        else:
            asset_turnover = 0
            roa = 0

        ratios.append({
            'Category': 'Efficiency',
            'Ratio': 'Asset Turnover',
            'Formula': 'Revenue / Total Assets',
            'Value': asset_turnover,
            'Benchmark': '0.8 - 1.2',
            'Interpretation': 'How efficiently assets are used to generate revenue'
        })

        ratios.append({
            'Category': 'Efficiency',
            'Ratio': 'Return on Assets (ROA)',
            'Formula': '(Net Income / Total Assets) × 100',
            'Value': roa,
            'Benchmark': '5 - 15%',
            'Interpretation': 'Profitability relative to assets'
        })

        # LEVERAGE RATIOS
        if equity != 0:
            roe = (net_income / equity) * 100
            debt_to_equity = total_liab / equity
        else:
            roe = 0
            debt_to_equity = 0

        ratios.append({
            'Category': 'Leverage',
            'Ratio': 'Return on Equity (ROE)',
            'Formula': '(Net Income / Equity) × 100',
            'Value': roe,
            'Benchmark': '15 - 25%',
            'Interpretation': 'Return generated on shareholder investment'
        })

        ratios.append({
            'Category': 'Leverage',
            'Ratio': 'Debt-to-Equity',
            'Formula': 'Total Liabilities / Total Equity',
            'Value': debt_to_equity,
            'Benchmark': '0.5 - 1.0',
            'Interpretation': 'Financial leverage and solvency'
        })

        df_ratios = pd.DataFrame(ratios)
        return df_ratios

    except Exception as e:
        print(f"Error calculating ratios: {e}")
        return None

def calculate_variance_analysis(current_period_id, previous_period_id, budget_period_id=None):
    """
    Calculate variance analysis
    Variance = Actual - Budget (or Previous Period)
    """
    try:
        conn = get_connection()

        df_current = pd.read_sql_query('''
            SELECT mis_head, final_closing_balance as amount
            FROM trial_balance_final
            WHERE period_id = ?
            GROUP BY mis_head
        ''', conn, params=(current_period_id,))

        df_previous = pd.read_sql_query('''
            SELECT mis_head, final_closing_balance as amount
            FROM trial_balance_final
            WHERE period_id = ?
            GROUP BY mis_head
        ''', conn, params=(previous_period_id,)) if previous_period_id else None

        conn.close()

        variance_data = []

        for _, row in df_current.iterrows():
            mis_head = row['mis_head']
            current_amt = row['amount']

            prev_amt = 0
            if df_previous is not None:
                prev_row = df_previous[df_previous['mis_head'] == mis_head]
                if len(prev_row) > 0:
                    prev_amt = prev_row.iloc[0]['amount']

            variance = current_amt - prev_amt
            if prev_amt != 0:
                variance_pct = (variance / prev_amt) * 100
            else:
                variance_pct = 0 if variance == 0 else 100

            variance_data.append({
                'MIS Head': mis_head,
                'Current': current_amt,
                'Previous': prev_amt,
                'Variance': variance,
                'Variance %': variance_pct,
                'Status': 'Positive' if variance > 0 else 'Negative' if variance < 0 else 'Neutral'
            })

        df_variance = pd.DataFrame(variance_data)
        df_variance = df_variance.sort_values('Variance', ascending=False)
        return df_variance

    except Exception as e:
        print(f"Error in variance analysis: {e}")
        return None
