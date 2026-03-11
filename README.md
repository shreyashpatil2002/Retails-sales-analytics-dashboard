# Retail Sales Analytics Dashboard

A complete, production-ready dashboard for analyzing SuperStore sales data, delivering business insights via Python, SQL, and Excel. Built for the Deloitte Technology Internship application.

## 🚀 Features
- **ETL Pipeline**: Pandas to SQLAlchemy to SQLite. Handles dirty dates, nulls, duplicates.
- **Analytics**: 12 SQL queries covering RFM segmentation, profit margins, and revenue trends.
- **Dashboard**: Interactive Streamlit app with Plotly visualizations.
- **Export**: OpenPyXL-formatted automated Excel reports.

## 📥 Setup Instructions
1. **Clone the repository** or download the source code.
2. **Install requirements**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Get the Data**:
   Download the Kaggle "Sample - Superstore" CSV dataset.
   Place the file in `data/raw_sales.csv`.
4. **Run the Dashboard**:
   ```bash
   streamlit run app.py
   ```

## 📊 Demo
*(Add demo GIF here)*
