import pandas as pd
from datetime import datetime, timedelta
from src.database.db_manager import DatabaseManager

class SalesAnalyzer:
    def __init__(self):
        self.db = DatabaseManager()
    
    def daily_sales_report(self, date=None):
        """Generate comprehensive daily sales report"""
        if date is None:
            date = datetime.now().date()
        
        query = """
        SELECT 
            s.date,
            p.name as product_name,
            c.name as customer_name,
            s.quantity,
            s.total_price
        FROM sales s
        JOIN products p ON s.product_id = p.id
        JOIN customers c ON s.customer_id = c.id
        WHERE DATE(s.date) = :date
        """
        
        df = pd.read_sql_query(
            query, 
            self.db.engine, 
            params={'date': date}
        )
        
        if df.empty:
            return None
            
        # Calculate metrics
        report = {
            'date': date,
            'total_sales': len(df),
            'total_revenue': df['total_price'].sum(),
            'total_items_sold': df['quantity'].sum(),
            'average_order_value': df['total_price'].mean(),
            'top_products': df.groupby('product_name')['quantity'].sum()
                              .nlargest(3).to_dict(),
            'sales_by_hour': df['date'].dt.hour.value_counts().sort_index().to_dict()
        }
        
        return report
    
    def revenue_trends(self, days=30):
        """Analyze revenue trends over time"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        query = """
        SELECT 
            DATE(s.date) as sale_date,
            SUM(s.total_price) as daily_revenue,
            COUNT(DISTINCT s.customer_id) as unique_customers,
            COUNT(s.id) as transaction_count
        FROM sales s
        WHERE s.date BETWEEN :start_date AND :end_date
        GROUP BY DATE(s.date)
        ORDER BY sale_date
        """
        
        df = pd.read_sql_query(
            query,
            self.db.engine,
            params={'start_date': start_date, 'end_date': end_date}
        )
        
        # Add moving averages
        df['moving_avg_7d'] = df['daily_revenue'].rolling(window=7, min_periods=1).mean()
        
        return df