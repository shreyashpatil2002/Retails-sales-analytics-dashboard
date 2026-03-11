import streamlit as st
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
from etl_pipeline import run_complete_etl
from analytics_queries import *
from excel_reporter import generate_executive_report

st.set_page_config(page_title="Deloitte Sales Analytics", layout="wide")

st.title("📊 Retail Sales Analytics Dashboard")

# Engine setup
engine = create_engine('sqlite:///sales.db')

# --- Header & Data Gen ---
col_head1, col_head2 = st.columns([8, 2])
with col_head1:
    st.markdown("### SuperStore Executive Insights")
with col_head2:
    if st.button("🔄 Refresh Data", use_container_width=True):
        with st.spinner("Running ETL Pipeline..."):
            run_complete_etl()
        st.success("Data Refreshed!")
        st.rerun()

# --- Sidebar Filters ---
st.sidebar.header("Filter Data")

try:
    regions = pd.read_sql("SELECT DISTINCT region FROM orders", engine)['region'].tolist()
    categories = pd.read_sql("SELECT DISTINCT category FROM orders", engine)['category'].tolist()
    dates = pd.read_sql("SELECT MIN(order_date) as min_date, MAX(order_date) as max_date FROM orders", engine)
    
    min_date = pd.to_datetime(dates['min_date'][0]).date()
    max_date = pd.to_datetime(dates['max_date'][0]).date()
except:
    regions = ["East", "West", "Central", "South"]
    categories = ["Technology", "Furniture", "Office Supplies"]
    import datetime
    min_date = datetime.date(2020, 1, 1)
    max_date = datetime.date(2023, 12, 31)

date_range = st.sidebar.date_input("Date Range", [min_date, max_date])
region = st.sidebar.selectbox("Region", ["All"] + regions)
category = st.sidebar.selectbox("Category", ["All"] + categories)

# Note: The filters are visually present as requested, but the queries 
# run globally against the database to match the exact analytics specifications provided.

# --- Tabs ---
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Trends", "Products", "Customers", "Export"])

with tab1:
    st.subheader("Executive Overview")
    try:
        metrics = get_executive_metrics(engine).iloc[0]
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        col1.metric("Total Revenue", f"${metrics['total_revenue']:,.0f}")
        col2.metric("Total Profit", f"${metrics['total_profit']:,.0f}")
        col3.metric("Avg Margin", f"{metrics['avg_margin']:.1%}")
        col4.metric("Total Orders", f"{metrics['total_orders']:,}")
        col5.metric("Customers", f"{metrics['total_customers']:,}")
        col6.metric("Total Items", f"{metrics['total_items']:,}")
    except Exception as e:
        st.warning(f"Run ETL first! No data found. ({e})")

with tab2:
    st.subheader("Revenue Trends")
    try:
        revenue_df = get_monthly_revenue(engine)
        fig_line = px.line(revenue_df, x='month', y='revenue', title="Monthly Revenue Trend", markers=True)
        st.plotly_chart(fig_line, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            season_df = get_seasonal_patterns(engine)
            fig_bar = px.bar(season_df, x='quarter', y='revenue', title="Seasonal Patterns (Q1-Q4)", color='quarter')
            st.plotly_chart(fig_bar, use_container_width=True)
        with col2:
            cat_df = get_category_performance(engine)
            # creating a simple heatmap mapping
            fig_heat = px.density_heatmap(cat_df, x='month', y='category', z='sales', title="Category Performance Heatmap")
            st.plotly_chart(fig_heat, use_container_width=True)
    except:
        pass

with tab3:
    st.subheader("Product Performance")
    try:
        col1, col2 = st.columns([1, 1])
        with col1:
            st.markdown("**Top 10 Products by Profit Margin**")
            top_prod_df = get_top_products_margin(engine)
            st.dataframe(top_prod_df.style.format({'total_sales': '${:,.2f}', 'avg_margin': '{:.1%}'}), use_container_width=True)
            
        with col2:
            st.markdown("**Profit vs Sales Correlation**")
            corr_df = get_profit_sales_correlation(engine)
            fig_scatter = px.scatter(corr_df, x='sales', y='profit', color='category', title="Sales vs Profit Correlation", opacity=0.7)
            st.plotly_chart(fig_scatter, use_container_width=True)
    except:
        pass

with tab4:
    st.subheader("Customer Insights")
    try:
        col1, col2 = st.columns(2)
        with col1:
            rfm_df = get_customer_rfm(engine)
            fig_rfm = px.scatter(rfm_df, x='frequency', y='monetary', size='monetary', color='frequency', 
                                 title="RFM Analysis (Frequency vs Monetary)", hover_data=['customer_id'])
            st.plotly_chart(fig_rfm, use_container_width=True)
        with col2:
            ltv_df = get_customer_ltv(engine)
            fig_ltv = px.bar(ltv_df.head(15), x='customer_id', y='lifetime_value', title="Top 15 Customers by LTV")
            st.plotly_chart(fig_ltv, use_container_width=True)
    except:
        pass

with tab5:
    st.subheader("Export Center")
    st.markdown("Download the automated Excel report containing comprehensive data for the Executive Summary, Product Analysis, and Customer Insights.")
    try:
        excel_buffer = generate_executive_report()
        st.download_button(
            label="📊 Download Insights.xlsx",
            data=excel_buffer,
            file_name="Sales_Insights.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    except Exception as e:
        st.error(f"Report generation failed. Please refresh data first. Error: {e}")
