import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from src.database.db_manager import DatabaseManager
from src.analytics.reports import SalesAnalyzer

# Page config
st.set_page_config(
    page_title="Smart Inventory Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize
@st.cache_resource
def init_db():
    return DatabaseManager()

@st.cache_resource
def init_analyzer():
    return SalesAnalyzer()

db = init_db()
analyzer = init_analyzer()

# Sidebar
with st.sidebar:
    st.title("📊 Smart Inventory")
    st.markdown("---")
    
    # Date range selector
    st.subheader("📅 Date Range")
    date_option = st.selectbox(
        "Select period",
        ["Today", "Last 7 Days", "Last 30 Days", "This Month", "Custom"],
        index=2
    )
    
    if date_option == "Custom":
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start date", datetime.now() - timedelta(days=30))
        with col2:
            end_date = st.date_input("End date", datetime.now())
    
    st.markdown("---")
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_resource.clear()
        st.rerun()
    
    if st.button("📥 Export Report", use_container_width=True):
        st.info("Export feature coming soon!")
    
    st.markdown("---")
    st.caption("v1.0.0 | Smart Inventory System")

# Main content
st.title("📊 Sales & Inventory Dashboard")
st.markdown(f"### {datetime.now().strftime('%A, %B %d, %Y')}")

# KPI Cards
try:
    # Get today's sales
    today_report = analyzer.daily_sales_report()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # FIX: Check if today_report exists and has total_revenue
        if today_report and 'total_revenue' in today_report:
            revenue = today_report['total_revenue']
        else:
            revenue = 0
        st.metric(
            "Today's Revenue",
            f"${revenue:,.2f}",
            delta=None,
            help="Total sales revenue for today"
        )
    
    with col2:
        low_stock = db.get_low_stock_products()
        # FIX: Check if low_stock is DataFrame and not empty
        low_stock_count = len(low_stock) if low_stock is not None and not low_stock.empty else 0
        st.metric(
            "Low Stock Items",
            low_stock_count,
            delta=None,
            help="Products below reorder level"
        )
    
    with col3:
        # Total products
        products_df = pd.read_sql_query(
            "SELECT COUNT(*) as count FROM products", 
            db.engine
        )
        # FIX: Safely get the count
        product_count = products_df.iloc[0]['count'] if not products_df.empty else 0
        st.metric("Total Products", product_count, help="Active products in inventory")
    
    with col4:
        # Total customers
        customers_df = pd.read_sql_query(
            "SELECT COUNT(*) as count FROM customers", 
            db.engine
        )
        # FIX: Safely get the count
        customer_count = customers_df.iloc[0]['count'] if not customers_df.empty else 0
        st.metric("Total Customers", customer_count, help="Registered customers")
        
except Exception as e:
    st.error(f"Error loading KPIs: {str(e)}")
    # Show fallback metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Today's Revenue", "$0", help="No data available")
    with col2:
        st.metric("Low Stock Items", "0", help="No data available")
    with col3:
        st.metric("Total Products", "0", help="No data available")
    with col4:
        st.metric("Total Customers", "0", help="No data available")
        
st.markdown("---")

# Charts Row 1
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Revenue Trend (30 Days)")
    try:
        revenue_trends = analyzer.revenue_trends()
        
        if not revenue_trends.empty:
            # Ensure data is properly formatted
            revenue_trends['sale_date'] = pd.to_datetime(revenue_trends['sale_date']).dt.strftime('%Y-%m-%d')
            revenue_trends['daily_revenue'] = pd.to_numeric(revenue_trends['daily_revenue'], errors='coerce').fillna(0)
            revenue_trends['moving_avg_7d'] = pd.to_numeric(revenue_trends['moving_avg_7d'], errors='coerce').fillna(0)
            
            # Create figure using go.Figure (NOT px.line - this fixes the error!)
            fig = go.Figure()
            
            # Add daily revenue bars
            fig.add_trace(go.Bar(
                x=revenue_trends['sale_date'],
                y=revenue_trends['daily_revenue'],
                name='Daily Revenue',
                marker_color='rgb(55, 83, 109)',
                opacity=0.7,
                hovertemplate='Date: %{x}<br>Revenue: $%{y:,.2f}<extra></extra>'
            ))
            
            # Add moving average line
            fig.add_trace(go.Scatter(
                x=revenue_trends['sale_date'],
                y=revenue_trends['moving_avg_7d'],
                name='7-Day Average',
                line=dict(color='red', width=3, dash='dash'),
                mode='lines+markers',
                marker=dict(size=4),
                hovertemplate='Date: %{x}<br>7-Day Avg: $%{y:,.2f}<extra></extra>'
            ))
            
            fig.update_layout(
                title={
                    'text': "Daily Revenue with 7-Day Moving Average",
                    'y':0.95,
                    'x':0.5,
                    'xanchor': 'center',
                    'yanchor': 'top'
                },
                xaxis_title="Date",
                yaxis_title="Revenue ($)",
                hovermode='x unified',
                barmode='group',
                height=400,
                template='plotly_white',
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )
            
            # Fix: use width parameter instead of use_container_width
            st.plotly_chart(fig, use_container_width=True)  # This is still valid for now
            
            # Show summary stats
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                avg_revenue = revenue_trends['daily_revenue'].mean()
                st.metric("Avg Daily Revenue", f"${avg_revenue:,.2f}")
            with col_b:
                peak_revenue = revenue_trends['daily_revenue'].max()
                peak_date = revenue_trends.loc[revenue_trends['daily_revenue'].idxmax(), 'sale_date']
                st.metric("Peak Day", f"${peak_revenue:,.2f}", help=f"Peak on {peak_date}")
            with col_c:
                total_revenue = revenue_trends['daily_revenue'].sum()
                st.metric("Total (30 Days)", f"${total_revenue:,.2f}")
        else:
            st.info("📊 No revenue data available for the selected period")
            
    except Exception as e:
        st.error(f"Error loading revenue data: {str(e)}")
        st.info("Add some sales data to see revenue trends!")

with col2:
    st.subheader("⚠️ Low Stock Alert")
    try:
        low_stock = db.get_low_stock_products()
        
        if low_stock is not None and not low_stock.empty:
            # Add severity levels
            low_stock['severity'] = low_stock['stock'].apply(
                lambda x: 'Critical' if x <= 5 else ('Warning' if x <= 10 else 'Monitor')
            )
            
            # Create figure using go.Figure
            fig = go.Figure()
            
            # Color mapping
            colors = {'Critical': 'red', 'Warning': 'orange', 'Monitor': 'gold'}
            
            # Add bars with different colors based on severity
            for severity in ['Critical', 'Warning', 'Monitor']:
                severity_data = low_stock[low_stock['severity'] == severity]
                if not severity_data.empty:
                    fig.add_trace(go.Bar(
                        x=severity_data['name'],
                        y=severity_data['stock'],
                        name=severity,
                        marker_color=colors[severity],
                        text=severity_data['stock'],
                        textposition='outside',
                        hovertemplate='Product: %{x}<br>Stock: %{y}<br>Severity: ' + severity + '<extra></extra>'
                    ))
            
            # Add reorder level line
            fig.add_hline(
                y=10, 
                line_dash="dash", 
                line_color="gray",
                annotation_text="Reorder Level (10)",
                annotation_position="bottom right",
                opacity=0.5
            )
            
            fig.update_layout(
                title={
                    'text': f"Low Stock Items ({len(low_stock)} items)",
                    'y':0.95,
                    'x':0.5,
                    'xanchor': 'center',
                    'yanchor': 'top'
                },
                xaxis_title="Product",
                yaxis_title="Current Stock",
                xaxis_tickangle=-45,
                height=400,
                template='plotly_white',
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ),
                barmode='group'
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Show critical items in expander
            critical = low_stock[low_stock['severity'] == 'Critical']
            if not critical.empty:
                with st.expander("🚨 Critical Items - Order Immediately!", expanded=True):
                    for _, row in critical.iterrows():
                        st.error(f"**{row['name']}** - Only {row['stock']} left! (Reorder at {row['reorder_level']})")
        else:
            st.success("✅ All products are well-stocked! No items below reorder level.")
            
    except Exception as e:
        st.error(f"Error checking inventory: {str(e)}")

st.markdown("---")

# Top Products Table
st.subheader("🏆 Top Selling Products")
try:
    top_products_query = """
    SELECT 
        p.name as "Product Name",
        SUM(s.quantity) as "Units Sold",
        COUNT(DISTINCT s.customer_id) as "Unique Customers",
        SUM(s.total_price) as "Total Revenue",
        ROUND(AVG(s.total_price), 2) as "Avg Order Value",
        p.stock as "Current Stock"
    FROM sales s
    JOIN products p ON s.product_id = p.id
    GROUP BY p.id, p.name, p.stock
    ORDER BY SUM(s.total_price) DESC
    LIMIT 10
    """
    top_products = pd.read_sql_query(top_products_query, db.engine)
    
    if not top_products.empty:
        # Format currency columns
        display_df = top_products.copy()
        display_df['Total Revenue'] = display_df['Total Revenue'].apply(lambda x: f"${x:,.2f}")
        display_df['Avg Order Value'] = display_df['Avg Order Value'].apply(lambda x: f"${x:,.2f}")
        
        # Fix: use width parameter instead of use_container_width
        st.dataframe(
            display_df,
            use_container_width=True,  # This is still valid for now
            hide_index=True,
            column_config={
                "Product Name": "Product",
                "Units Sold": st.column_config.NumberColumn("Units", format="%d"),
                "Unique Customers": st.column_config.NumberColumn("Customers", format="%d"),
                "Total Revenue": "Revenue",
                "Avg Order Value": "Avg Order",
                "Current Stock": st.column_config.NumberColumn("Stock", format="%d")
            }
        )
    else:
        st.info("No sales data available")
        
except Exception as e:
    st.error(f"Error loading top products: {str(e)}")

# Recent Sales
st.subheader("🔄 Recent Transactions")
try:
    recent_sales_query = """
    SELECT 
        datetime(s.date) as "Date",
        c.name as "Customer",
        p.name as "Product",
        s.quantity as "Qty",
        s.total_price as "Amount"
    FROM sales s
    JOIN customers c ON s.customer_id = c.id
    JOIN products p ON s.product_id = p.id
    ORDER BY s.date DESC
    LIMIT 10
    """
    recent_sales = pd.read_sql_query(recent_sales_query, db.engine)
    
    if not recent_sales.empty:
        # Format datetime
        recent_sales['Date'] = pd.to_datetime(recent_sales['Date']).dt.strftime('%Y-%m-%d %H:%M')
        recent_sales['Amount'] = recent_sales['Amount'].apply(lambda x: f"${x:,.2f}")
        
        st.dataframe(
            recent_sales,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No recent sales")
        
except Exception as e:
    st.error(f"Error loading recent sales: {str(e)}")

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.caption(f"🕒 Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
with col2:
    st.caption("📊 Smart Inventory Management System")
with col3:
    st.caption("⚡ Real-time analytics dashboard")