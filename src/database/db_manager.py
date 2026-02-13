from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
from .models import Base, Product, Customer, Sale
import pandas as pd

class DatabaseManager:
    def __init__(self, db_path='data/inventory.db'):
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def add_sale(self, product_id, customer_id, quantity):
        """Record a sale and update inventory"""
        session = self.Session()
        try:
            # Get product and check stock
            product = session.query(Product).get(product_id)
            if not product:
                return {"success": False, "error": "Product not found"}
            
            if product.stock < quantity:
                return {"success": False, "error": f"Insufficient stock. Available: {product.stock}"}
            
            # Create sale
            total = product.price * quantity
            sale = Sale(
                product_id=product_id,
                customer_id=customer_id,
                quantity=quantity,
                total_price=total,
                date=datetime.now()
            )
            
            # Update stock
            product.stock -= quantity
            
            session.add(sale)
            session.commit()
            
            return {"success": True, "sale_id": sale.id, "total": total}
            
        except Exception as e:
            session.rollback()
            return {"success": False, "error": str(e)}
        finally:
            session.close()
    
    def get_low_stock_products(self, threshold=None):
        """Get products below reorder level"""
        session = self.Session()
        try:
            query = session.query(Product).filter(
                Product.stock <= Product.reorder_level
            )
            if threshold:
                query = query.filter(Product.stock <= threshold)
            
            return pd.read_sql(query.statement, session.bind)
        finally:
            session.close()