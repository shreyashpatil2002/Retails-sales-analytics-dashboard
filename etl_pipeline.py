import pandas as pd
from sqlalchemy import create_engine
import os

def ensure_data_dir():
    os.makedirs('data', exist_ok=True)

def run_complete_etl():
    """Day 1: Load → Clean → SQL in 50 lines"""
    ensure_data_dir()
    
    if not os.path.exists('data/raw_sales.csv') and not os.path.exists('Superstore.csv'):
        print("❌ Error: Valid data not found. Please download the CSV first.")
        # Create a mock dataset for testing if it's missing just so the app doesn't crash entirely
        print("⚠️ Generating mock data for demonstration.")
        data = {
            'order_id': ['CA-2023-100', 'CA-2023-101', 'CA-2023-102', 'US-2023-200'],
            'order_date': ['2023-01-05', '2023-02-14', '2023-03-22', '2023-04-10'],
            'customer_id': ['CG-12520', 'CG-12520', 'DV-13045', 'SO-20335'],
            'product_name': ['Widget A', 'Widget B', 'Widget A', 'Widget C'],
            'category': ['Technology', 'Office Supplies', 'Technology', 'Furniture'],
            'sales': [250.0, 15.0, 300.0, 500.0],
            'quantity': [2, 3, 2, 1],
            'profit': [25.0, 5.0, 30.0, 100.0],
            'region': ['East', 'West', 'East', 'South']
        }
        pd.DataFrame(data).to_csv('data/raw_sales.csv', index=False)

    engine = create_engine('sqlite:///sales.db')
    
    # Load raw data
    if os.path.exists('Superstore.csv'):
        df = pd.read_csv('Superstore.csv', encoding='latin1')
        # Standardize column names to match what the app expects
        df.columns = df.columns.str.lower().str.replace(' ', '_').str.replace('-', '_')
    else:
        df = pd.read_csv('data/raw_sales.csv', encoding='latin1')
        df.columns = df.columns.str.lower().str.replace(' ', '_').str.replace('-', '_')
        
    # Data cleaning (Deloitte quality standards)
    df['order_date'] = pd.to_datetime(df['order_date'], format='mixed', dayfirst=True, errors='coerce')
    df['profit_margin'] = df['profit'] / df['sales']
    df.dropna(subset=['sales', 'quantity', 'order_date'], inplace=True)
    df.drop_duplicates(subset=['order_id'], inplace=True)
    
    # Business calculations
    df['month'] = df['order_date'].dt.strftime('%Y-%m')
    df['quarter'] = 'Q' + df['order_date'].dt.quarter.astype(str)
    df['customer_ltv'] = df.groupby('customer_id')['sales'].transform('sum')
    
    # Save to SQL
    df.to_sql('orders', engine, if_exists='replace', index=False)
    print(f"✅ ETL Complete: {len(df)} records processed")

if __name__ == '__main__':
    run_complete_etl()
