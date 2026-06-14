"""
TJC FINANCE MIS PLATFORM - Phase 1
Professional Web-Based Finance Management System
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys

# Import database functions
from database import (
    init_database, add_period, get_periods, add_gl_mis_mapping,
    get_gl_mis_mapping, import_trial_balance, add_gl_provision,
    calculate_final_trial_balance, get_final_trial_balance,
    get_mis_summary, export_trial_balance_to_excel
)

# Configure Streamlit
st.set_page_config(
    page_title="TJC Finance MIS",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional look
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
    </style>
""", unsafe_allow_html=True)

# Initialize database
init_database()

# ==================== SIDEBAR NAVIGATION ====================
st.sidebar.markdown("# 📊 TJC Finance MIS")
st.sidebar.markdown("---")

menu = st.sidebar.radio(
    "Select Module:",
    [
        "Dashboard",
        "Period Management",
        "GL-MIS Mapping",
        "Trial Balance Import",
        "GL Provisions",
        "Final Trial Balance",
        "MIS Summary",
        "Reports"
    ],
    help="Navigate through different modules"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📋 System Info")
st.sidebar.info("""
**TJC Finance MIS Platform**
Version: 1.0 (Phase 1)

**Features:**
- Period Management
- Trial Balance Import
- GL-MIS Mapping
- Provision Tracking
- Final Closing Calculation

**Support:** Robin Jain
""")

# ==================== DASHBOARD ====================
if menu == "Dashboard":
    st.markdown('<div class="main-header">📊 Finance MIS Dashboard</div>', unsafe_allow_html=True)

    periods_df = get_periods()

    if len(periods_df) == 0:
        st.markdown('<div class="info-box">ℹ️ No periods created yet. Start by creating a period in <b>Period Management</b>.</div>', unsafe_allow_html=True)
    else:
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label="📅 Total Periods",
                value=len(periods_df),
                delta="Active"
            )

        with col2:
            latest_period = periods_df.iloc[0]
            st.metric(
                label="🔄 Latest Period",
                value=latest_period['period_name'],
            )

        with col3:
            gl_mappings = len(get_gl_mis_mapping())
            st.metric(
                label="🔗 GL-MIS Mappings",
                value=gl_mappings,
            )

        st.markdown("---")
        st.markdown('<div class="sub-header">📈 Recent Periods</div>', unsafe_allow_html=True)
        st.dataframe(
            periods_df[['period_name', 'period_date', 'created_at']].head(5),
            use_container_width=True,
            hide_index=True
        )

# ==================== PERIOD MANAGEMENT ====================
elif menu == "Period Management":
    st.markdown('<div class="main-header">📅 Period Management</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="sub-header">➕ Create New Period</div>', unsafe_allow_html=True)

        period_name = st.text_input(
            "Period Name (e.g., 2026-03, Mar-26)",
            placeholder="2026-03",
            help="Enter period in format YYYY-MM or similar"
        )

        period_date = st.date_input(
            "Period Date",
            help="Select the end date of this period"
        )

        if st.button("✅ Create Period", use_container_width=True, type="primary"):
            if period_name:
                period_id = add_period(period_name, period_date.isoformat())
                if period_id:
                    st.markdown(f'<div class="success-box">✓ Period "{period_name}" created successfully! (ID: {period_id})</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="error-box">✗ Period "{period_name}" already exists!</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="error-box">✗ Please enter a period name</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="sub-header">📋 Existing Periods</div>', unsafe_allow_html=True)
        periods_df = get_periods()

        if len(periods_df) > 0:
            st.dataframe(
                periods_df[['period_id', 'period_name', 'period_date']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No periods created yet.")

# ==================== GL-MIS MAPPING ====================
elif menu == "GL-MIS Mapping":
    st.markdown('<div class="main-header">🔗 GL-MIS Mapping</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Add Mapping", "View Mappings"])

    with tab1:
        st.markdown('<div class="sub-header">➕ Add GL-MIS Mapping</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            gl_code = st.text_input(
                "GL Code",
                placeholder="e.g., 5940010-TJCL-140",
                help="Enter the GL account code"
            )

            gl_name = st.text_input(
                "GL Name",
                placeholder="e.g., Travelling-Foreign expenses",
                help="Enter the GL account name"
            )

        with col2:
            mis_head = st.text_input(
                "MIS Head",
                placeholder="e.g., Travel & Transport",
                help="Enter the MIS category for this GL"
            )

            mis_category = st.text_input(
                "MIS Category (Optional)",
                placeholder="e.g., Expense",
                help="High-level category"
            )

        if st.button("✅ Add Mapping", use_container_width=True, type="primary"):
            if gl_code and mis_head:
                success = add_gl_mis_mapping(gl_code, gl_name, mis_head, mis_category)
                if success:
                    st.markdown(f'<div class="success-box">✓ Mapping added: {gl_code} → {mis_head}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="error-box">✗ Error adding mapping</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="error-box">✗ GL Code and MIS Head are required</div>', unsafe_allow_html=True)

        # Bulk import option
        st.markdown("---")
        st.markdown('<div class="sub-header">📤 Bulk Upload GL-MIS Mappings</div>', unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Upload Excel file with GL-MIS mappings",
            type="xlsx",
            help="File should have columns: GL Code, GL Name, MIS Head, MIS Category"
        )

        if uploaded_file:
            try:
                df_mappings = pd.read_excel(uploaded_file)
                st.dataframe(df_mappings.head(5), use_container_width=True)

                if st.button("✅ Import All Mappings", use_container_width=True, type="primary"):
                    count = 0
                    for _, row in df_mappings.iterrows():
                        add_gl_mis_mapping(
                            row.get('GL Code', row.get('MainAccount', '')),
                            row.get('GL Name', row.get('Name', '')),
                            row.get('MIS Head', ''),
                            row.get('MIS Category', '')
                        )
                        count += 1

                    st.markdown(f'<div class="success-box">✓ {count} mappings imported successfully!</div>', unsafe_allow_html=True)
            except Exception as e:
                st.markdown(f'<div class="error-box">✗ Error: {str(e)}</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="sub-header">📋 Existing Mappings</div>', unsafe_allow_html=True)

        mappings_df = get_gl_mis_mapping()

        if len(mappings_df) > 0:
            st.dataframe(
                mappings_df[['gl_code', 'gl_name', 'mis_head', 'mis_category']],
                use_container_width=True,
                hide_index=True
            )
            st.metric(label="Total Mappings", value=len(mappings_df))
        else:
            st.info("No GL-MIS mappings created yet.")

# ==================== TRIAL BALANCE IMPORT ====================
elif menu == "Trial Balance Import":
    st.markdown('<div class="main-header">📥 Trial Balance Import</div>', unsafe_allow_html=True)

    periods_df = get_periods()

    if len(periods_df) == 0:
        st.markdown('<div class="error-box">✗ No periods found. Create a period first in <b>Period Management</b>.</div>', unsafe_allow_html=True)
    else:
        col1, col2 = st.columns(2)

        with col1:
            selected_period = st.selectbox(
                "Select Period",
                periods_df['period_name'].values,
                help="Choose the period for this trial balance"
            )

            period_id = periods_df[periods_df['period_name'] == selected_period]['period_id'].values[0]

        with col2:
            st.info(f"Period ID: {period_id}")

        st.markdown("---")
        st.markdown('<div class="sub-header">📤 Upload Trial Balance</div>', unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Upload Trial Balance Excel file",
            type="xlsx",
            help="File should have columns: GL Code, GL Name, Opening Balance, Debit, Credit, Closing Balance"
        )

        if uploaded_file:
            try:
                # Try to read with flexible header
                df_tb = pd.read_excel(uploaded_file, sheet_name='TB-UK', header=1)

                st.markdown('<div class="info-box">✓ File loaded successfully</div>', unsafe_allow_html=True)
                st.write(f"**Rows:** {len(df_tb)} | **Columns:** {len(df_tb.columns)}")

                # Show preview
                st.markdown("**Preview:**")
                st.dataframe(df_tb.head(10), use_container_width=True)

                if st.button("✅ Import Trial Balance", use_container_width=True, type="primary"):
                    success = import_trial_balance(period_id, df_tb)
                    if success:
                        st.markdown(f'<div class="success-box">✓ {len(df_tb)} GL accounts imported successfully!</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="error-box">✗ Error importing trial balance</div>', unsafe_allow_html=True)

            except Exception as e:
                st.markdown(f'<div class="error-box">✗ Error reading file: {str(e)}</div>', unsafe_allow_html=True)

# ==================== GL PROVISIONS ====================
elif menu == "GL Provisions":
    st.markdown('<div class="main-header">🎯 GL Provisions</div>', unsafe_allow_html=True)

    periods_df = get_periods()

    if len(periods_df) == 0:
        st.markdown('<div class="error-box">✗ No periods found.</div>', unsafe_allow_html=True)
    else:
        selected_period_name = st.selectbox(
            "Select Period",
            periods_df['period_name'].values,
            key="prov_period"
        )

        period_id = periods_df[periods_df['period_name'] == selected_period_name]['period_id'].values[0]

        col1, col2, col3 = st.columns(3)

        with col1:
            gl_code = st.text_input(
                "GL Code",
                placeholder="e.g., 5940010-TJCL-140",
                help="Enter the GL code to add provision for"
            )

        with col2:
            provision_amount = st.number_input(
                "Provision Amount",
                value=0.0,
                help="Enter the provision amount"
            )

        with col3:
            provision_type = st.selectbox(
                "Provision Type",
                ["Accrual", "Allowance", "Reserve", "Other"]
            )

        description = st.text_area(
            "Description/Remarks",
            placeholder="e.g., Q4 pending invoices",
            height=80
        )

        col1, col2 = st.columns(2)

        with col1:
            created_by = st.text_input(
                "Created By",
                placeholder="Your name",
                value="Finance Team"
            )

        if st.button("✅ Add Provision", use_container_width=True, type="primary"):
            if gl_code and provision_amount != 0:
                success = add_gl_provision(
                    period_id, gl_code, provision_amount,
                    provision_type, description, created_by
                )
                if success:
                    st.markdown(f'<div class="success-box">✓ Provision added: {gl_code} → {provision_amount}</div>', unsafe_allow_html=True)
                    st.rerun()
                else:
                    st.markdown('<div class="error-box">✗ Error adding provision</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="error-box">✗ GL Code and Amount are required</div>', unsafe_allow_html=True)

# ==================== FINAL TRIAL BALANCE ====================
elif menu == "Final Trial Balance":
    st.markdown('<div class="main-header">✅ Final Trial Balance</div>', unsafe_allow_html=True)

    periods_df = get_periods()

    if len(periods_df) == 0:
        st.markdown('<div class="error-box">✗ No periods found.</div>', unsafe_allow_html=True)
    else:
        selected_period_name = st.selectbox(
            "Select Period",
            periods_df['period_name'].values,
            key="final_period"
        )

        period_id = periods_df[periods_df['period_name'] == selected_period_name]['period_id'].values[0]

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔄 Calculate Final Trial Balance", use_container_width=True, type="primary"):
                success = calculate_final_trial_balance(period_id)
                if success:
                    st.markdown('<div class="success-box">✓ Final trial balance calculated!</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="error-box">✗ Error calculating final trial balance</div>', unsafe_allow_html=True)

        with col2:
            if st.button("💾 Export to Excel", use_container_width=True):
                filename = export_trial_balance_to_excel(period_id)
                st.markdown(f'<div class="success-box">✓ Exported to {filename}</div>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown('<div class="sub-header">📊 Final Trial Balance</div>', unsafe_allow_html=True)

        df_final = get_final_trial_balance(period_id)

        if len(df_final) > 0:
            # Format for display
            df_display = df_final.copy()
            for col in ['raw_closing_balance', 'provision_amount', 'final_closing_balance']:
                df_display[col] = df_display[col].apply(lambda x: f"₹ {x:,.2f}")

            st.dataframe(df_display, use_container_width=True, hide_index=True)

            # Summary
            st.markdown("---")
            col1, col2, col3 = st.columns(3)

            with col1:
                total_raw = df_final['raw_closing_balance'].sum()
                st.metric("Total Raw Closing", f"₹ {total_raw:,.2f}")

            with col2:
                total_prov = df_final['provision_amount'].sum()
                st.metric("Total Provisions", f"₹ {total_prov:,.2f}")

            with col3:
                total_final = df_final['final_closing_balance'].sum()
                st.metric("Total Final Closing", f"₹ {total_final:,.2f}")
        else:
            st.info("No data available. Please import trial balance and add provisions first.")

# ==================== MIS SUMMARY ====================
elif menu == "MIS Summary":
    st.markdown('<div class="main-header">📈 MIS Summary</div>', unsafe_allow_html=True)

    periods_df = get_periods()

    if len(periods_df) == 0:
        st.markdown('<div class="error-box">✗ No periods found.</div>', unsafe_allow_html=True)
    else:
        selected_period_name = st.selectbox(
            "Select Period",
            periods_df['period_name'].values,
            key="mis_period"
        )

        period_id = periods_df[periods_df['period_name'] == selected_period_name]['period_id'].values[0]

        df_mis = get_mis_summary(period_id)

        if len(df_mis) > 0:
            st.markdown('<div class="sub-header">MIS Summary by Head</div>', unsafe_allow_html=True)

            df_display = df_mis.copy()
            for col in ['raw_total', 'provision_total', 'final_total']:
                df_display[col] = df_display[col].apply(lambda x: f"₹ {x:,.2f}")

            st.dataframe(df_display, use_container_width=True, hide_index=True)

            # Chart
            import plotly.express as px

            fig = px.bar(
                df_mis,
                x='mis_head',
                y=['raw_total', 'provision_total', 'final_total'],
                barmode='group',
                title='MIS Summary Comparison',
                labels={'value': 'Amount (₹)', 'variable': 'Type'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No MIS data available.")

# ==================== REPORTS ====================
elif menu == "Reports":
    st.markdown('<div class="main-header">📄 Reports</div>', unsafe_allow_html=True)

    st.markdown('<div class="sub-header">Coming Soon in Phase 2</div>', unsafe_allow_html=True)

    st.info("""
    **Phase 2 Reports:**
    - Trial Balance Comparison (Month-over-Month)
    - Expense Schedule Analysis
    - Provision Tracking Report
    - Variance Analysis

    **Phase 3 Reports:**
    - Financial Statements (P&L, Balance Sheet, Cash Flow)
    - Financial Ratios
    - Executive Dashboard
    """)

st.sidebar.markdown("---")
st.sidebar.markdown("**Built with ❤️ for TJC Finance Team**")
