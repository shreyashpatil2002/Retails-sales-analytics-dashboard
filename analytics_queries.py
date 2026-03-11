import pandas as pd

# Q1: Monthly revenue trend (3 years)
def get_monthly_revenue(engine):
    return pd.read_sql("""
        SELECT month, SUM(sales) as revenue
        FROM orders
        GROUP BY month
        ORDER BY month
    """, engine)

# Q2: Top 10 products by profit margin
def get_top_products_margin(engine):
    return pd.read_sql("""
        SELECT product_name, category, SUM(sales) as total_sales, AVG(profit_margin) as avg_margin
        FROM orders
        GROUP BY product_name, category
        ORDER BY avg_margin DESC
        LIMIT 10
    """, engine)

# Q3: Customer RFM segmentation
def get_customer_rfm(engine):
    return pd.read_sql("""
        SELECT customer_id, 
               MAX(order_date) as last_order,
               COUNT(order_id) as frequency,
               SUM(sales) as monetary
        FROM orders
        GROUP BY customer_id
    """, engine)

# Q4: Category performance heatmap
def get_category_performance(engine):
    return pd.read_sql("""
        SELECT category, month, SUM(sales) as sales, SUM(profit) as profit
        FROM orders
        GROUP BY category, month
        ORDER BY category, month
    """, engine)

# Q5: Regional sales leaders
def get_regional_leaders(engine):
    return pd.read_sql("""
        SELECT region, SUM(sales) as total_sales, SUM(profit) as total_profit
        FROM orders
        GROUP BY region
        ORDER BY total_sales DESC
    """, engine)

# Q6: Profit vs Sales correlation
def get_profit_sales_correlation(engine):
    return pd.read_sql("""
        SELECT sales, profit, category
        FROM orders
    """, engine)

# Q7: Seasonal patterns (Q1-Q4)
def get_seasonal_patterns(engine):
    return pd.read_sql("""
        SELECT quarter, SUM(sales) as revenue
        FROM orders
        GROUP BY quarter
        ORDER BY quarter
    """, engine)

# Q8: Customer lifetime value
def get_customer_ltv(engine):
    return pd.read_sql("""
        SELECT customer_id, MAX(customer_ltv) as lifetime_value
        FROM orders
        GROUP BY customer_id
        ORDER BY lifetime_value DESC
        LIMIT 50
    """, engine)

# Q9: Inventory turnover ratio
def get_inventory_turnover(engine):
    return pd.read_sql("""
        SELECT product_name, SUM(quantity) as total_quantity
        FROM orders
        GROUP BY product_name
        ORDER BY total_quantity DESC
        LIMIT 10
    """, engine)

# Q10: Discount impact analysis (Proxy via profit margin)
def get_discount_impact(engine):
    return pd.read_sql("""
        SELECT CASE WHEN profit_margin < 0 THEN 'Loss/Discounted' ELSE 'Profitable' END as status,
               COUNT(*) as orders_count,
               SUM(sales) as total_sales
        FROM orders
        GROUP BY status
    """, engine)

# Q11: Returning customer rate
def get_returning_customer_rate(engine):
    return pd.read_sql("""
        WITH CustReturns AS (
            SELECT customer_id, COUNT(order_id) as frequency
            FROM orders
            GROUP BY customer_id
        )
        SELECT 
            SUM(CASE WHEN frequency > 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as return_rate
        FROM CustReturns
    """, engine)

# Q12: Executive summary metrics
def get_executive_metrics(engine):
    return pd.read_sql("""
        SELECT 
            SUM(sales) as total_revenue,
            SUM(profit) as total_profit,
            AVG(profit_margin) as avg_margin,
            COUNT(DISTINCT customer_id) as total_customers,
            COUNT(order_id) as total_orders,
            SUM(quantity) as total_items
        FROM orders
    """, engine)

# Helper for KPI cards
def get_total_revenue(engine):
    return pd.read_sql("SELECT SUM(sales) as revenue FROM orders", engine)

def get_total_profit(engine):
    return pd.read_sql("SELECT SUM(profit) as profit FROM orders", engine)

def get_total_orders(engine):
    return pd.read_sql("SELECT COUNT(order_id) as orders FROM orders", engine)
