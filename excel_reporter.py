import pandas as pd
import io
from sqlalchemy import create_engine
from analytics_queries import get_executive_metrics, get_top_products_margin, get_customer_rfm

def generate_executive_report(where_clause=""):
    engine = create_engine('sqlite:///sales.db')
    
    try:
        exec_df = get_executive_metrics(engine, where_clause)
        prod_df = get_top_products_margin(engine, where_clause)
        cust_df = get_customer_rfm(engine, where_clause)
    except Exception as e:
        print(f"Error generating report data: {e}")
        exec_df = pd.DataFrame()
        prod_df = pd.DataFrame()
        cust_df = pd.DataFrame()

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        exec_df.to_excel(writer, sheet_name='Executive Summary', index=False)
        prod_df.to_excel(writer, sheet_name='Product Analysis', index=False)
        cust_df.to_excel(writer, sheet_name='Customer Insights', index=False)
        
        # Auto-format width
        for sheet_name in writer.sheets:
            worksheet = writer.sheets[sheet_name]
            for col in worksheet.columns:
                max_width = 0
                column = [cell for cell in col]
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_width:
                            max_width = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_width + 2, 50)
                worksheet.column_dimensions[col[0].column_letter].width = adjusted_width
                
    buffer.seek(0)
    return buffer
