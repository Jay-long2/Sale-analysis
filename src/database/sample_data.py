from faker import Faker
import random
from datetime import datetime, timedelta
from .db_manager import DatabaseManager
from .models import Product, Customer, Sale

fake = Faker()

def generate_sample_data():
    db = DatabaseManager()
    session = db.Session()
    
    # Clear existing data
    session.query(Sale).delete()
    session.query(Product).delete()
    session.query(Customer).delete()
    
    # Add products
    products = []
    product_names = [
        "Wireless Mouse", "Mechanical Keyboard", "4K Monitor", 
        "USB-C Hub", "Noise-Cancelling Headphones", "Webcam",
        "External SSD", "Gaming Chair", "Desk Lamp", "Laptop Stand"
    ]
    
    for name in product_names:
        product = Product(
            name=name,
            price=round(random.uniform(20, 500), 2),
            stock=random.randint(5, 50),
            reorder_level=10
        )
        session.add(product)
        products.append(product)
    
    # Add customers
    customers = []
    for _ in range(20):
        customer = Customer(
            name=fake.name(),
            email=fake.email(),
            phone=fake.phone_number()
        )
        session.add(customer)
        customers.append(customer)
    
    session.commit()
    
    # Add sales (last 30 days)
    for _ in range(200):
        product = random.choice(products)
        customer = random.choice(customers)
        quantity = random.randint(1, 5)
        days_ago = random.randint(0, 30)
        sale_date = datetime.now() - timedelta(days=days_ago)
        
        sale = Sale(
            product_id=product.id,
            customer_id=customer.id,
            quantity=quantity,
            total_price=product.price * quantity,
            date=sale_date
        )
        
        # Update stock (don't go below 0)
        product.stock = max(0, product.stock - quantity)
        
        session.add(sale)
    
    session.commit()
    session.close()
    
    print("✅ Sample data generated successfully!")

if __name__ == "__main__":
    generate_sample_data()