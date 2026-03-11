import pandas as pd

# Q1: Monthly revenue trend (3 years)
def get_monthly_revenue(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT month, SUM(sales) as revenue
        FROM orders
        {where_clause}
        GROUP BY month
        ORDER BY month
    """, engine)

# Q2: Top 10 products by profit margin
def get_top_products_margin(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT product_name, category, SUM(sales) as total_sales, AVG(profit_margin) as avg_margin
        FROM orders
        {where_clause}
        GROUP BY product_name, category
        ORDER BY avg_margin DESC
        LIMIT 10
    """, engine)

# Q3: Customer RFM segmentation
def get_customer_rfm(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT customer_id, 
               MAX(order_date) as last_order,
               COUNT(order_id) as frequency,
               SUM(sales) as monetary
        FROM orders
        {where_clause}
        GROUP BY customer_id
    """, engine)

# Q4: Category performance heatmap
def get_category_performance(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT category, month, SUM(sales) as sales, SUM(profit) as profit
        FROM orders
        {where_clause}
        GROUP BY category, month
        ORDER BY category, month
    """, engine)

# Q5: Regional sales leaders
def get_regional_leaders(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT region, SUM(sales) as total_sales, SUM(profit) as total_profit
        FROM orders
        {where_clause}
        GROUP BY region
        ORDER BY total_sales DESC
    """, engine)

# Q6: Profit vs Sales correlation
def get_profit_sales_correlation(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT sales, profit, category
        FROM orders
        {where_clause}
    """, engine)

# Q7: Seasonal patterns (Q1-Q4)
def get_seasonal_patterns(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT quarter, SUM(sales) as revenue
        FROM orders
        {where_clause}
        GROUP BY quarter
        ORDER BY quarter
    """, engine)

# Q8: Customer lifetime value
def get_customer_ltv(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT customer_id, MAX(customer_ltv) as lifetime_value
        FROM orders
        {where_clause}
        GROUP BY customer_id
        ORDER BY lifetime_value DESC
        LIMIT 50
    """, engine)

# Q9: Inventory turnover ratio
def get_inventory_turnover(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT product_name, SUM(quantity) as total_quantity
        FROM orders
        {where_clause}
        GROUP BY product_name
        ORDER BY total_quantity DESC
        LIMIT 10
    """, engine)

# Q10: Discount impact analysis (Proxy via profit margin)
def get_discount_impact(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT CASE WHEN profit_margin < 0 THEN 'Loss/Discounted' ELSE 'Profitable' END as status,
               COUNT(*) as orders_count,
               SUM(sales) as total_sales
        FROM orders
        {where_clause}
        GROUP BY status
    """, engine)

# Q11: Returning customer rate
def get_returning_customer_rate(engine, where_clause=""):
    where_with_and = f"WHERE {where_clause[6:]} AND" if where_clause.strip().startswith("WHERE") else "WHERE"
    # Handling CTE complex WHERE
    return pd.read_sql(f"""
        WITH CustReturns AS (
            SELECT customer_id, COUNT(order_id) as frequency
            FROM orders
            {where_clause}
            GROUP BY customer_id
        )
        SELECT 
            SUM(CASE WHEN frequency > 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as return_rate
        FROM CustReturns
    """, engine)

# Q12: Executive summary metrics
def get_executive_metrics(engine, where_clause=""):
    return pd.read_sql(f"""
        SELECT 
            SUM(sales) as total_revenue,
            SUM(profit) as total_profit,
            AVG(profit_margin) as avg_margin,
            COUNT(DISTINCT customer_id) as total_customers,
            COUNT(DISTINCT order_id) as total_orders,
            SUM(quantity) as total_items
        FROM orders
        {where_clause}
    """, engine)

# Helper for KPI cards
def get_total_revenue(engine, where_clause=""):
    return pd.read_sql(f"SELECT SUM(sales) as revenue FROM orders {where_clause}", engine)

def get_total_profit(engine, where_clause=""):
    return pd.read_sql(f"SELECT SUM(profit) as profit FROM orders {where_clause}", engine)

def get_total_orders(engine, where_clause=""):
    return pd.read_sql(f"SELECT COUNT(order_id) as orders FROM orders {where_clause}", engine)
