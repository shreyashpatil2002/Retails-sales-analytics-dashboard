import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from sqlalchemy import create_engine
from etl_pipeline import run_complete_etl
from analytics_queries import *

st.set_page_config(page_title="Retail Analytics Dashboard", layout="wide", initial_sidebar_state="expanded")

# --- Custom CSS for the Theme ---
st.markdown("""
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Main Background */
    .stApp {
        background-color: #f1f5f9 !important;
    }
    
    /* Sidebar */
    .stSidebar {
        background-color: #ffffff !important;
        border-right: 1px solid #e2e8f0;
    }
    
    /* Hide top padding */
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2rem !important;
    }
    
    .card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
        margin-bottom: 20px;
    }
    
    .card-title {
        color: #475569;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 8px;
    }
    
    .card-value {
        color: #0f172a;
        font-size: 26px;
        font-weight: 700;
        margin-bottom: 4px;
    }
    
    .card-subtitle {
        color: #64748b;
        font-size: 12px;
        display: flex;
        justify-content: space-between;
    }
    
    .trend-up {
        color: #22c55e;
        font-weight: 600;
    }
    .trend-down {
        color: #ef4444;
        font-weight: 600;
    }
    
    hr {
        margin: 10px 0;
        border-bottom: 1px solid #e2e8f0;
    }
    
    .premium-box {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 15px;
        margin-top: 20px;
        text-align: center;
    }
    .premium-btn {
        background-color: #3b82f6;
        color: white;
        border-radius: 8px;
        padding: 8px 15px;
        font-size: 13px;
        font-weight: 600;
        margin-top: 10px;
        display: inline-block;
        width: 100%;
        text-decoration: none;
    }
    
    /* Top Bar Styling */
    .top-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background-color: transparent;
        padding-bottom: 15px;
    }
    
    .chart-box {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    
    .chart-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Engine setup
engine = create_engine('sqlite:///sales.db')

# --- Sidebar UI ---
st.sidebar.markdown("""
<div style='display: flex; align-items: center; gap: 10px; font-size: 20px; font-weight: 700; color: #0f172a; margin-bottom: 20px;'>
    <i class='fa-solid fa-sun' style='color: #3b82f6; font-size: 24px;'></i> Superstore
</div>
<div style='border: 1px solid #e2e8f0; border-radius: 8px; padding: 10px; display: flex; justify-content: space-between; margin-bottom: 25px;'>
    <span style='font-size: 13px; font-weight: 600; color: #0f172a;'><i class='fa-solid fa-bolt' style='color: #3b82f6;'></i> Pro Analytics</span>
    <i class='fa-solid fa-chevron-down' style='color: #64748b;'></i>
</div>
""", unsafe_allow_html=True)

nav = st.sidebar.radio("Navigation", ["Dashboard", "Distribution", "Customers", "Reports"], label_visibility="collapsed")

st.sidebar.markdown("""
<div class='premium-box'>
    <div style='font-size: 13px; font-weight: 700; color: #3b82f6;'>Free Account Version</div>
    <div style='font-size: 12px; color: #64748b; margin-top: 5px;'>Use the AI assistant to get deeper insights.</div>
    <a href='#' class='premium-btn'>Upgrade Premium</a>
</div>
""", unsafe_allow_html=True)

# Add standard filtering silently below the premium box
with st.sidebar.expander("Filter Controls (⚙️)", expanded=True):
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

    date_range = st.date_input("Date Range", [min_date, max_date])
    region = st.selectbox("Region", ["All"] + regions)
    category = st.selectbox("Category", ["All"] + categories)

    if st.button("🔄 Refresh Data", use_container_width=True):
        with st.spinner("Running ETL Pipeline..."):
            run_complete_etl()
        st.success("Data Refreshed!")
        st.rerun()

conditions = []
if len(date_range) == 2:
    start_date, end_date = date_range
    conditions.append(f"order_date >= '{start_date}' AND order_date <= '{end_date}'")
if region and region != "All":
    conditions.append(f"region = '{region}'")
if category and category != "All":
    conditions.append(f"category = '{category}'")

where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""

# --- Top Header ---
col_head1, col_head2 = st.columns([1, 1])
with col_head1:
    st.markdown(f"<h2 style='color: #0f172a; font-weight: 700; margin: 0;'>{nav}</h2>", unsafe_allow_html=True)
with col_head2:
    st.markdown("""
    <div style='display: flex; justify-content: flex-end; align-items: center; gap: 15px;'>
        <div style='background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 6px 12px; font-size: 14px; color: #94a3b8;'><i class='fa-solid fa-magnifying-glass'></i> Search</div>
        <div style='position: relative; cursor: pointer;'><i class='fa-regular fa-envelope' style='font-size: 18px; color: #475569;'></i><span style='position: absolute; top: -5px; right: -5px; background: #3b82f6; color: white; border-radius: 50%; width: 14px; height: 14px; font-size: 9px; display: flex; align-items: center; justify-content: center;'>1</span></div>
        <i class='fa-regular fa-bell' style='font-size: 18px; color: #475569; cursor: pointer;'></i>
        <img src='https://ui-avatars.com/api/?name=Admin+User&background=0f172a&color=fff' width='32' style='border-radius: 50%;'>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

if nav == "Dashboard":
    # Get metrics
    try:
        metrics = get_executive_metrics(engine, where_clause).iloc[0]
    except:
        metrics = pd.Series({'total_revenue': 0, 'total_profit': 0, 'total_customers': 0, 'total_orders': 0, 'total_items': 0, 'avg_margin': 0})

    # --- KPI Cards ---
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class='card'>
            <div style='display:flex; justify-content:space-between'>
                <div class='card-title'>Total Sales Revenue</div>
                <i class='fa-solid fa-arrow-trend-up trend-up' style='background: #dcfce7; padding: 5px; border-radius: 6px;'></i>
            </div>
            <div class='card-value'>${metrics['total_revenue']:,.2f}</div>
            <div class='card-subtitle'>
                <span>Aggregate across {region} region</span>
                <span class='trend-up'>↗ Healthy</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        margin_color = "trend-up" if metrics['avg_margin'] > 0.1 else "trend-down"
        margin_bg = "#dcfce7" if metrics['avg_margin'] > 0.1 else "#fee2e2"
        st.markdown(f"""
        <div class='card'>
            <div style='display:flex; justify-content:space-between'>
                <div class='card-title'>Total Profit Realized</div>
                <i class='fa-solid fa-piggy-bank {margin_color}' style='background: {margin_bg}; padding: 5px; border-radius: 6px;'></i>
            </div>
            <div class='card-value'>${metrics['total_profit']:,.2f}</div>
            <div class='card-subtitle'>
                <span>Avg Margin: {metrics['avg_margin']:.1%}</span>
                <span class='{margin_color}'>{"↗" if metrics['avg_margin'] > 0.1 else "↘"} Yield</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='card'>
            <div style='display:flex; justify-content:space-between'>
                <div class='card-title'>Total Orders Placed</div>
                <i class='fa-solid fa-cart-shopping trend-up' style='background: #eff6ff; padding: 5px; border-radius: 6px; color: #3b82f6;'></i>
            </div>
            <div class='card-value'>{metrics['total_orders']:,}</div>
            <div class='card-subtitle'>
                <span>By {metrics['total_customers']} Unique Customers</span>
                <span class='trend-up'>↗ Volume</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # --- Main Large Chart ---
    st.markdown("<div class='chart-box'>", unsafe_allow_html=True)
    st.markdown("""
    <div class='chart-header'>
        <div style='font-size: 15px; font-weight: 700; color: #0f172a;'>Monthly Revenue & Profit Trends</div>
        <div style='display:flex; gap: 10px;'>
            <div style='border: 1px solid #e2e8f0; border-radius: 6px; padding: 5px 10px; font-size: 12px; font-weight: 600; color: #475569;'><i class='fa-solid fa-circle' style='color:#3b82f6; font-size: 8px;'></i> Revenue</div>
            <div style='border: 1px solid #e2e8f0; border-radius: 6px; padding: 5px 10px; font-size: 12px; font-weight: 600; color: #475569;'><i class='fa-solid fa-circle' style='color:#22c55e; font-size: 8px;'></i> Profit</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    try:
        monthly_df = pd.read_sql(f"SELECT month, SUM(sales) as Sales, SUM(profit) as Profit FROM orders {where_clause} GROUP BY month ORDER BY month", engine)
        
        fig_main = go.Figure()
        # Green line (Profit)
        fig_main.add_trace(go.Scatter(x=monthly_df['month'], y=monthly_df['Profit'], mode='lines',
                                      line=dict(color='#22c55e', width=2), name='Profit'))
        
        # Blue line with fill (Sales)
        fig_main.add_trace(go.Scatter(x=monthly_df['month'], y=monthly_df['Sales'], mode='lines',
                                      line=dict(color='#3b82f6', width=2), fill='tozeroy',
                                      fillcolor='rgba(59, 130, 246, 0.05)', name='Revenue'))

        fig_main.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(t=0, b=0, l=0, r=0),
            height=280,
            showlegend=False,
            hovermode='x unified',
            yaxis=dict(
                gridcolor='#f1f5f9',
                zerolinecolor='#f1f5f9',
                tickfont=dict(color='#94a3b8')
            ),
            xaxis=dict(
                gridcolor='rgba(0,0,0,0)',
                tickfont=dict(color='#94a3b8'),
                tickformat='%b'
            )
        )
        st.plotly_chart(fig_main, use_container_width=True)
    except:
        pass
    st.markdown("</div>", unsafe_allow_html=True)

    # --- Two Bottom Charts ---
    col_b1, col_b2 = st.columns([1, 1])

    with col_b1:
        st.markdown("<div class='chart-box'>", unsafe_allow_html=True)
        st.markdown("""
        <div class='chart-header'>
            <div style='font-size: 15px; font-weight: 700; color: #0f172a;'>Profitability by Category</div>
            <div style='border: 1px solid #e2e8f0; border-radius: 6px; padding: 2px 8px;'><i class='fa-solid fa-ellipsis'></i></div>
        </div>
        """, unsafe_allow_html=True)
        try:
            cat_trend_df = pd.read_sql(f"SELECT month, category, SUM(profit) as profit FROM orders {where_clause} GROUP BY month, category", engine)
            cats = cat_trend_df['category'].unique() if len(cat_trend_df) > 0 else []
            
            # Dynamically assign colors to any categories found in the data
            palette = ["#3b82f6", "#22c55e", "#8b5cf6", "#f59e0b", "#ef4444", "#14b8a6", "#10b981", "#f43f5e"]
            color_map = {cat: palette[i % len(palette)] for i, cat in enumerate(cats)}
            
            fig_smooth = go.Figure()
            for cat in cats:
                cat_data = cat_trend_df[cat_trend_df['category'] == cat]
                fig_smooth.add_trace(go.Scatter(x=cat_data['month'], y=cat_data['profit'], mode='lines',
                                               line=dict(shape='spline', smoothing=0.3, width=2, color=color_map.get(cat, "#3b82f6")),
                                               name=cat))
            fig_smooth.update_layout(
                hovermode='x unified',
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=220,
                margin=dict(t=10, b=0, l=0, r=0), showlegend=False,
                xaxis=dict(showgrid=True, gridcolor='#f8fafc', gridwidth=1, griddash='dash', tickfont=dict(color='#94a3b8')),
                yaxis=dict(showgrid=False, zeroline=False, tickfont=dict(color='#94a3b8', size=10))
            )
            st.plotly_chart(fig_smooth, use_container_width=True)
            
            # Generate Legend Mimicking Dynamically
            html_legend = "<div style='display: flex; justify-content: center; gap: 20px; margin-top: 10px; flex-wrap: wrap;'>"
            for cat in cats:
                color = color_map.get(cat, '#3b82f6')
                html_legend += f"<span style='font-size: 12px; font-weight: 600; color: #0f172a;'><span style='color: {color};'>●</span> {cat}</span>"
            html_legend += "</div>"
            st.markdown(html_legend, unsafe_allow_html=True)
        except:
            pass
        st.markdown("</div>", unsafe_allow_html=True)

    with col_b2:
        st.markdown("<div class='chart-box'>", unsafe_allow_html=True)
        st.markdown("""
        <div class='chart-header'>
            <div style='font-size: 15px; font-weight: 700; color: #0f172a;'>Yearly Sales vs Profit</div>
            <div style='border: 1px solid #e2e8f0; border-radius: 6px; padding: 5px 10px; font-size: 12px; font-weight: 600; color: #0f172a;'>View Details <i class='fa-solid fa-chevron-down'></i></div>
        </div>
        """, unsafe_allow_html=True)
        try:
            cust_df = pd.read_sql(f"SELECT strftime('%Y', order_date) as year, SUM(sales) as metrics_val, SUM(profit) as metrics_val2 FROM orders {where_clause} GROUP BY strftime('%Y', order_date)", engine)
            if len(cust_df) > 8: cust_df = cust_df.tail(8) # Limit years
            
            fig_bar = go.Figure()
            # Bottom vertical bars (green) for profit (scaled up slightly for visibility if much smaller)
            fig_bar.add_trace(go.Bar(x=cust_df['year'], y=cust_df['metrics_val2'], name='Profit', marker_color='#22c55e', width=0.15))
            # Top vertical bars (blue) over the top for sales
            fig_bar.add_trace(go.Bar(x=cust_df['year'], y=cust_df['metrics_val'], name='Sales', marker_color='#3b82f6', width=0.15))
            
            fig_bar.update_layout(
                barmode='stack', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=240,
                margin=dict(t=10, b=0, l=0, r=0), showlegend=False,
                yaxis=dict(gridcolor='#f1f5f9', tickfont=dict(color='#94a3b8')),
                xaxis=dict(tickfont=dict(color='#64748b'))
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        except:
            pass
        st.markdown("</div>", unsafe_allow_html=True)

elif nav == "Distribution":
    st.markdown("<div class='chart-box'>", unsafe_allow_html=True)
    st.markdown("### Category Distribution")
    try:
        dist_df = pd.read_sql(f"SELECT category, SUM(sales) as sales FROM orders {where_clause} GROUP BY category", engine)
        fig_donut = px.pie(dist_df, values='sales', names='category', hole=0.5, 
                           color_discrete_sequence=["#3b82f6", "#22c55e", "#8b5cf6", "#f59e0b", "#ef4444"])
        fig_donut.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_donut, use_container_width=True)
    except: pass
    st.markdown("</div>", unsafe_allow_html=True)

elif nav == "Customers":
    st.markdown("<div class='chart-box'>", unsafe_allow_html=True)
    st.markdown("### Top Customer Insights")
    try:
        rfm_df = get_customer_ltv(engine, where_clause)
        # Fix columns
        rfm_df.columns = ["Customer ID", "Lifetime Value"]
        st.dataframe(rfm_df.head(20), use_container_width=True, hide_index=True)
    except: pass
    st.markdown("</div>", unsafe_allow_html=True)

elif nav == "Reports":
    st.markdown("<div class='chart-box'>", unsafe_allow_html=True)
    st.markdown("### Data Export")
    st.markdown("Download all filtered data locally.")
    try:
        raw_df = pd.read_sql(f"SELECT * FROM orders {where_clause}", engine)
        csv = raw_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Data as CSV",
            data=csv,
            file_name='retail_export.csv',
            mime='text/csv',
        )
    except: pass
    st.markdown("</div>", unsafe_allow_html=True)

