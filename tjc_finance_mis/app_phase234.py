"""
TJC FINANCE MIS PLATFORM - COMPLETE (Phases 1, 2, 3)
Professional Web-Based Financial Management System
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys

# Import all modules
from database import (
    init_database, add_period, get_periods, add_gl_mis_mapping,
    get_gl_mis_mapping, import_trial_balance, add_gl_provision,
    calculate_final_trial_balance, get_final_trial_balance,
    get_mis_summary, export_trial_balance_to_excel
)
from expense_module import (
    import_expense_schedule, create_expense_pivot,
    match_vendors, align_expense_provisions, add_expense_provision,
    get_expense_provisions_for_period, link_expense_to_gl
)
from reporting_module import (
    generate_income_statement, generate_balance_sheet,
    calculate_financial_ratios, calculate_variance_analysis
)

# Configure Streamlit
st.set_page_config(
    page_title="TJC Finance MIS",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3em;
        color: #1f77b4;
        font-weight: bold;
        text-align: center;
        margin-bottom: 30px;
    }
    .sub-header {
        font-size: 1.5em;
        color: #2c3e50;
        font-weight: bold;
        margin-top: 20px;
        margin-bottom: 10px;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        color: #856404;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize database
init_database()

# ==================== SIDEBAR NAVIGATION ====================
st.sidebar.markdown("# 📊 TJC Finance MIS")
st.sidebar.markdown("**Complete Platform (Phases 1, 2, 3)**")
st.sidebar.markdown("---")

# Create tabs for organization
menu = st.sidebar.radio(
    "📋 Select Module:",
    [
        "Dashboard",
        "━━━ PHASE 1: CORE ━━━",
        "Period Management",
        "GL-MIS Mapping",
        "Trial Balance Import",
        "GL Provisions",
        "Final Trial Balance",
        "━━━ PHASE 2: EXPENSE ━━━",
        "Expense Schedule Import",
        "Expense Pivot & Provisions",
        "Vendor Alignment",
        "━━━ PHASE 3: REPORTING ━━━",
        "Income Statement (P&L)",
        "Balance Sheet",
        "Financial Ratios",
        "Variance Analysis",
        "Executive Dashboard"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📌 System Info")
st.sidebar.info("""
**TJC Finance MIS - v1.0**
All 3 Phases Complete ✅

**Features:**
- Trial Balance Management
- GL-MIS Mapping
- Provision Tracking
- Expense Scheduling
- Financial Statements
- Ratio Analysis
- Executive Reporting
""")

# ==================== DASHBOARD ====================
if menu == "Dashboard":
    st.markdown('<div class="main-header">📊 Finance MIS Dashboard</div>', unsafe_allow_html=True)

    periods_df = get_periods()

    if len(periods_df) == 0:
        st.markdown('<div class="info-box">ℹ️ No periods created yet. Start with <b>Period Management</b>.</div>', unsafe_allow_html=True)
    else:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(label="📅 Periods", value=len(periods_df))

        with col2:
            latest = periods_df.iloc[0]
            st.metric(label="🔄 Latest", value=latest['period_name'])

        with col3:
            gl_mappings = len(get_gl_mis_mapping())
            st.metric(label="🔗 GL-MIS Maps", value=gl_mappings)

        with col4:
            st.metric(label="✅ Status", value="Ready")

        st.markdown("---")
        st.markdown("### 📈 Recent Periods")
        st.dataframe(
            periods_df[['period_name', 'period_date']].head(5),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("---")
        st.markdown("### 🎯 Quick Actions")
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("➕ Create Period", use_container_width=True):
                st.session_state.show_period_form = True

        with col2:
            if st.button("📥 Import TB", use_container_width=True):
                st.session_state.show_tb_form = True

        with col3:
            if st.button("📊 View Reports", use_container_width=True):
                st.session_state.show_reports = True

# ==================== PHASE 1: CORE MODULES ====================

elif menu == "Period Management":
    st.markdown('<div class="main-header">📅 Period Management</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="sub-header">➕ Create New Period</div>', unsafe_allow_html=True)
        period_name = st.text_input("Period Name", placeholder="2026-03")
        period_date = st.date_input("Period Date")

        if st.button("✅ Create Period", use_container_width=True, type="primary"):
            if period_name:
                period_id = add_period(period_name, period_date.isoformat())
                if period_id:
                    st.markdown(f'<div class="success-box">✓ Period "{period_name}" created!</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="error-box">✗ Period already exists</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="sub-header">📋 Existing Periods</div>', unsafe_allow_html=True)
        periods_df = get_periods()
        if len(periods_df) > 0:
            st.dataframe(periods_df[['period_id', 'period_name', 'period_date']], use_container_width=True, hide_index=True)

elif menu == "GL-MIS Mapping":
    st.markdown('<div class="main-header">🔗 GL-MIS Mapping</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Add Mapping", "View Mappings"])

    with tab1:
        st.markdown('<div class="sub-header">➕ Add GL-MIS Mapping</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)

        with col1:
            gl_code = st.text_input("GL Code", placeholder="5940010-TJCL-140")
            gl_name = st.text_input("GL Name", placeholder="Travelling Expenses")

        with col2:
            mis_head = st.text_input("MIS Head", placeholder="Travel & Transport")
            mis_category = st.text_input("MIS Category (Optional)")

        if st.button("✅ Add Mapping", use_container_width=True, type="primary"):
            if gl_code and mis_head:
                add_gl_mis_mapping(gl_code, gl_name, mis_head, mis_category)
                st.markdown(f'<div class="success-box">✓ Mapped: {gl_code} → {mis_head}</div>', unsafe_allow_html=True)

    with tab2:
        mappings_df = get_gl_mis_mapping()
        if len(mappings_df) > 0:
            st.dataframe(mappings_df[['gl_code', 'gl_name', 'mis_head']], use_container_width=True, hide_index=True)
            st.metric(label="Total Mappings", value=len(mappings_df))

elif menu == "Trial Balance Import":
    st.markdown('<div class="main-header">📥 Trial Balance Import</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    if len(periods_df) == 0:
        st.markdown('<div class="error-box">Create a period first in Period Management</div>', unsafe_allow_html=True)
    else:
        selected_period = st.selectbox("Select Period", periods_df['period_name'].values)
        period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

        uploaded_file = st.file_uploader("Upload Trial Balance Excel", type="xlsx")
        if uploaded_file:
            df_tb = pd.read_excel(uploaded_file, sheet_name='TB-UK', header=1)
            st.dataframe(df_tb.head(5), use_container_width=True)

            if st.button("✅ Import", use_container_width=True, type="primary"):
                import_trial_balance(period_id, df_tb)
                st.markdown(f'<div class="success-box">✓ {len(df_tb)} GL accounts imported!</div>', unsafe_allow_html=True)

elif menu == "GL Provisions":
    st.markdown('<div class="main-header">🎯 GL Provisions</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    if len(periods_df) == 0:
        st.markdown('<div class="error-box">Create a period first</div>', unsafe_allow_html=True)
    else:
        selected_period = st.selectbox("Select Period", periods_df['period_name'].values, key="prov_period")
        period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

        col1, col2, col3 = st.columns(3)
        with col1:
            gl_code = st.text_input("GL Code")
        with col2:
            provision_amount = st.number_input("Amount", value=0.0)
        with col3:
            prov_type = st.selectbox("Type", ["Accrual", "Allowance", "Reserve"])

        description = st.text_area("Description", height=60)

        if st.button("✅ Add Provision", use_container_width=True, type="primary"):
            if gl_code:
                add_gl_provision(period_id, gl_code, provision_amount, prov_type, description, "Finance Team")
                st.markdown(f'<div class="success-box">✓ Provision added!</div>', unsafe_allow_html=True)

elif menu == "Final Trial Balance":
    st.markdown('<div class="main-header">✅ Final Trial Balance</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    selected_period = st.selectbox("Select Period", periods_df['period_name'].values, key="final_period")
    period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Calculate", use_container_width=True, type="primary"):
            calculate_final_trial_balance(period_id)
            st.markdown('<div class="success-box">✓ Calculated!</div>', unsafe_allow_html=True)

    with col2:
        if st.button("💾 Export Excel", use_container_width=True):
            export_trial_balance_to_excel(period_id)
            st.markdown('<div class="success-box">✓ Exported!</div>', unsafe_allow_html=True)

    df_final = get_final_trial_balance(period_id)
    if len(df_final) > 0:
        df_display = df_final.copy()
        for col in ['raw_closing_balance', 'provision_amount', 'final_closing_balance']:
            df_display[col] = df_display[col].apply(lambda x: f"₹ {x:,.2f}")

        st.dataframe(df_display, use_container_width=True, hide_index=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Raw Closing", f"₹ {df_final['raw_closing_balance'].sum():,.0f}")
        with col2:
            st.metric("Provisions", f"₹ {df_final['provision_amount'].sum():,.0f}")
        with col3:
            st.metric("Final Closing", f"₹ {df_final['final_closing_balance'].sum():,.0f}")

# ==================== PHASE 2: EXPENSE MODULES ====================

elif menu == "Expense Schedule Import":
    st.markdown('<div class="main-header">📥 Expense Schedule Import (Phase 2)</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    if len(periods_df) == 0:
        st.markdown('<div class="error-box">Create a period first</div>', unsafe_allow_html=True)
    else:
        selected_period = st.selectbox("Select Period", periods_df['period_name'].values, key="exp_period")
        period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

        st.markdown('<div class="sub-header">📤 Upload Expense Schedule</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Upload Expense Detail (RAW sheet)", type="xlsx")

        if uploaded_file:
            df_exp = pd.read_excel(uploaded_file, sheet_name='RAW', header=0)
            st.dataframe(df_exp.head(5), use_container_width=True)

            if st.button("✅ Import Expense Schedule", use_container_width=True, type="primary"):
                import_expense_schedule(period_id, df_exp)
                st.markdown(f'<div class="success-box">✓ {len(df_exp)} transactions imported!</div>', unsafe_allow_html=True)

elif menu == "Expense Pivot & Provisions":
    st.markdown('<div class="main-header">📊 Expense Pivot & Provisions (Phase 2)</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    selected_period = st.selectbox("Select Period", periods_df['period_name'].values, key="pivot_period")
    period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

    uploaded_file = st.file_uploader("Upload Expense Detail for Pivot", type="xlsx")

    if uploaded_file:
        df_exp_detail = pd.read_excel(uploaded_file, sheet_name='RAW', header=0)

        if st.button("🔄 Create Expense Pivot", use_container_width=True, type="primary"):
            df_pivot = create_expense_pivot(period_id, df_exp_detail)
            if df_pivot is not None:
                st.markdown(f'<div class="success-box">✓ Pivot created! {len(df_pivot)} Account-Vendor combinations</div>', unsafe_allow_html=True)
                st.dataframe(df_pivot, use_container_width=True, hide_index=True)

                # Download pivot
                csv = df_pivot.to_csv(index=False)
                st.download_button(
                    label="📥 Download Pivot as CSV",
                    data=csv,
                    file_name=f"Expense_Pivot_{selected_period}.csv",
                    mime="text/csv"
                )

elif menu == "Vendor Alignment":
    st.markdown('<div class="main-header">🔗 Vendor Alignment (Phase 2)</div>', unsafe_allow_html=True)

    st.markdown('<div class="info-box">ℹ️ Intelligently match vendors across months using fuzzy matching</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    if len(periods_df) >= 2:
        col1, col2 = st.columns(2)
        with col1:
            current_period = st.selectbox("Current Period", periods_df['period_name'].values, key="curr_align")
        with col2:
            previous_period = st.selectbox("Previous Period", periods_df['period_name'].values, key="prev_align")

        st.markdown("**Upload Files:**")
        col1, col2 = st.columns(2)
        with col1:
            curr_file = st.file_uploader("Current Month Expense Detail", type="xlsx", key="curr_file")
        with col2:
            prev_file = st.file_uploader("Previous Month Expense Pivot", type="xlsx", key="prev_file")

        if curr_file and prev_file:
            if st.button("🔄 Align Vendors", use_container_width=True, type="primary"):
                df_curr = pd.read_excel(curr_file, sheet_name='RAW', header=0)
                df_prev = pd.read_excel(prev_file, header=0)

                df_curr_pivot = create_expense_pivot(1, df_curr)
                df_aligned = align_expense_provisions(df_curr_pivot, df_prev)

                if df_aligned is not None:
                    st.markdown('<div class="success-box">✓ Vendors aligned! Review provisions below:</div>', unsafe_allow_html=True)
                    st.dataframe(df_aligned, use_container_width=True, hide_index=True)

                    # Download
                    csv = df_aligned.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Aligned Data",
                        data=csv,
                        file_name=f"Vendor_Aligned_{current_period}.csv",
                        mime="text/csv"
                    )

# ==================== PHASE 3: REPORTING MODULES ====================

elif menu == "Income Statement (P&L)":
    st.markdown('<div class="main-header">📈 Income Statement (Phase 3)</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    col1, col2 = st.columns(2)

    with col1:
        selected_period = st.selectbox("Select Period", periods_df['period_name'].values, key="pl_period")
        period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

    with col2:
        prev_period = st.selectbox("Compare with", ["None"] + periods_df['period_name'].values)

    if st.button("📊 Generate P&L", use_container_width=True, type="primary"):
        df_pl = generate_income_statement(period_id)
        if df_pl is not None:
            st.markdown('<div class="success-box">✓ P&L Generated!</div>', unsafe_allow_html=True)
            st.dataframe(df_pl, use_container_width=True, hide_index=True)

            csv = df_pl.to_csv(index=False)
            st.download_button(
                label="📥 Download P&L",
                data=csv,
                file_name=f"Income_Statement_{selected_period}.csv",
                mime="text/csv"
            )

elif menu == "Balance Sheet":
    st.markdown('<div class="main-header">💼 Balance Sheet (Phase 3)</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    selected_period = st.selectbox("Select Period", periods_df['period_name'].values, key="bs_period")
    period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

    if st.button("📊 Generate Balance Sheet", use_container_width=True, type="primary"):
        df_bs = generate_balance_sheet(period_id)
        if df_bs is not None:
            st.markdown('<div class="success-box">✓ Balance Sheet Generated!</div>', unsafe_allow_html=True)
            st.dataframe(df_bs, use_container_width=True, hide_index=True)

            csv = df_bs.to_csv(index=False)
            st.download_button(
                label="📥 Download Balance Sheet",
                data=csv,
                file_name=f"Balance_Sheet_{selected_period}.csv",
                mime="text/csv"
            )

elif menu == "Financial Ratios":
    st.markdown('<div class="main-header">📊 Financial Ratios (Phase 3)</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    selected_period = st.selectbox("Select Period", periods_df['period_name'].values, key="ratio_period")
    period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

    if st.button("📈 Calculate Ratios", use_container_width=True, type="primary"):
        df_ratios = calculate_financial_ratios(period_id)
        if df_ratios is not None:
            st.markdown('<div class="success-box">✓ Ratios Calculated!</div>', unsafe_allow_html=True)

            # Group by category
            for category in df_ratios['Category'].unique():
                st.markdown(f"### {category} Ratios")
                df_cat = df_ratios[df_ratios['Category'] == category]
                st.dataframe(df_cat[['Ratio', 'Formula', 'Value', 'Benchmark']], use_container_width=True, hide_index=True)

            csv = df_ratios.to_csv(index=False)
            st.download_button(
                label="📥 Download Ratios",
                data=csv,
                file_name=f"Financial_Ratios_{selected_period}.csv",
                mime="text/csv"
            )

elif menu == "Variance Analysis":
    st.markdown('<div class="main-header">📊 Variance Analysis (Phase 3)</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    col1, col2 = st.columns(2)

    with col1:
        current_period = st.selectbox("Current Period", periods_df['period_name'].values, key="var_curr")
    with col2:
        previous_period = st.selectbox("Compare to Period", periods_df['period_name'].values, key="var_prev")

    curr_id = periods_df[periods_df['period_name'] == current_period]['period_id'].values[0]
    prev_id = periods_df[periods_df['period_name'] == previous_period]['period_id'].values[0]

    if st.button("📊 Analyze Variance", use_container_width=True, type="primary"):
        df_var = calculate_variance_analysis(curr_id, prev_id)
        if df_var is not None:
            st.markdown('<div class="success-box">✓ Variance Analysis Complete!</div>', unsafe_allow_html=True)
            st.dataframe(df_var, use_container_width=True, hide_index=True)

            # Chart
            import plotly.express as px
            fig = px.bar(
                df_var,
                x='MIS Head',
                y='Variance',
                color='Status',
                title=f'Variance: {current_period} vs {previous_period}'
            )
            st.plotly_chart(fig, use_container_width=True)

            csv = df_var.to_csv(index=False)
            st.download_button(
                label="📥 Download Variance",
                data=csv,
                file_name=f"Variance_Analysis_{current_period}.csv",
                mime="text/csv"
            )

elif menu == "Executive Dashboard":
    st.markdown('<div class="main-header">📊 Executive Dashboard (Phase 3)</div>', unsafe_allow_html=True)

    periods_df = get_periods()
    if len(periods_df) == 0:
        st.markdown('<div class="error-box">No data available</div>', unsafe_allow_html=True)
    else:
        selected_period = st.selectbox("Select Period", periods_df['period_name'].values, key="exec_period")
        period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

        # Get data
        df_final = get_final_trial_balance(period_id)
        df_mis = get_mis_summary(period_id)

        # KPI Cards
        st.markdown("### 📊 Key Performance Indicators")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            total_assets = df_final['final_closing_balance'].sum()
            st.metric("Total Assets", f"₹ {total_assets:,.0f}")

        with col2:
            total_prov = df_final['provision_amount'].sum()
            st.metric("Total Provisions", f"₹ {total_prov:,.0f}")

        with col3:
            gl_count = len(df_final)
            st.metric("GL Accounts", gl_count)

        with col4:
            mis_count = len(df_mis)
            st.metric("MIS Heads", mis_count)

        # Charts
        st.markdown("---")
        st.markdown("### 📈 Charts & Visualizations")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Amount Distribution by MIS Head**")
            if len(df_mis) > 0:
                import plotly.express as px
                fig1 = px.pie(
                    df_mis,
                    values='final_total',
                    names='mis_head',
                    title='Final Closing by MIS Head'
                )
                st.plotly_chart(fig1, use_container_width=True)

        with col2:
            st.markdown("**Provision Analysis**")
            if len(df_mis) > 0:
                fig2 = px.bar(
                    df_mis,
                    x='mis_head',
                    y=['raw_total', 'provision_total', 'final_total'],
                    barmode='group',
                    title='Raw vs Provision vs Final'
                )
                st.plotly_chart(fig2, use_container_width=True)

        # Data Table
        st.markdown("---")
        st.markdown("### 📋 Detailed Data")
        if len(df_mis) > 0:
            df_display = df_mis.copy()
            for col in ['raw_total', 'provision_total', 'final_total']:
                df_display[col] = df_display[col].apply(lambda x: f"₹ {x:,.2f}")
            st.dataframe(df_display, use_container_width=True, hide_index=True)

# ==================== SEPARATOR ====================
elif "━━━" in menu:
    pass

st.sidebar.markdown("---")
st.sidebar.markdown("**✅ All Phases Complete!**")
st.sidebar.markdown("v1.0 | Production Ready")
