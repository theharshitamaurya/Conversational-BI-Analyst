# database/setup_db.py
import pandas as pd
from datetime import datetime, timedelta
import random
from database.mongo_client import mongo_client
from config import Config

def setup_sample_data():
    """Initialize MongoDB with sample business data"""
    
    db = mongo_client.db
    
    print("🔄 Setting up sample business data in MongoDB...")
    
    # Clear existing data
    db[Config.MONGO_COLLECTION_SALES].delete_many({})
    db[Config.MONGO_COLLECTION_CUSTOMERS].delete_many({})
    db[Config.MONGO_COLLECTION_FEEDBACK].delete_many({})
    db[Config.MONGO_COLLECTION_ORDERS].delete_many({})
    
    # Sample Sales Data
    sales_data = []
    products = ['Laptop', 'Phone', 'Tablet', 'Headphones', 'Monitor', 'Keyboard', 'Mouse', 'Webcam']
    regions = ['North', 'South', 'East', 'West']
    
    for i in range(500):
        sale_date = datetime.now() - timedelta(days=random.randint(0, 365))
        sales_data.append({
            'sale_id': f'S{i+1000}',
            'product': random.choice(products),
            'region': random.choice(regions),
            'quantity': random.randint(1, 10),
            'price': round(random.uniform(100, 2000), 2),
            'revenue': round(random.uniform(100, 20000), 2),
            'date': sale_date,
            'quarter': f'Q{(sale_date.month-1)//3 + 1}',
            'year': sale_date.year
        })
    
    db[Config.MONGO_COLLECTION_SALES].insert_many(sales_data)
    print(f"✅ Inserted {len(sales_data)} sales records")
    
    # Sample Customer Data
    customer_data = []
    segments = ['Premium', 'Standard', 'Basic']
    
    for i in range(200):
        customer_data.append({
            'customer_id': f'C{i+5000}',
            'name': f'Customer {i+1}',
            'email': f'customer{i+1}@example.com',
            'segment': random.choice(segments),
            'lifetime_value': round(random.uniform(500, 50000), 2),
            'join_date': datetime.now() - timedelta(days=random.randint(30, 1000)),
            'active': random.choice([True, False])
        })
    
    db[Config.MONGO_COLLECTION_CUSTOMERS].insert_many(customer_data)
    print(f"✅ Inserted {len(customer_data)} customer records")
    
    # Sample Feedback Data
    feedback_samples = [
        "Great product! Very satisfied with the purchase.",
        "Delivery was delayed but product quality is excellent.",
        "Not happy with customer service response time.",
        "Amazing experience, will definitely buy again!",
        "Product quality is okay but overpriced.",
        "Fast shipping and great packaging!",
        "Disappointed with the product quality.",
        "Customer support was very helpful.",
        "Product doesn't match the description.",
        "Highly recommend this to everyone!"
    ]
    
    feedback_data = []
    for i in range(300):
        feedback_data.append({
            'feedback_id': f'F{i+2000}',
            'customer_id': f'C{random.randint(5000, 5199)}',
            'feedback': random.choice(feedback_samples),
            'rating': random.randint(1, 5),
            'date': datetime.now() - timedelta(days=random.randint(0, 180)),
            'category': random.choice(['Product', 'Service', 'Delivery', 'Support'])
        })
    
    db[Config.MONGO_COLLECTION_FEEDBACK].insert_many(feedback_data)
    print(f"✅ Inserted {len(feedback_data)} feedback records")
    
    # Sample Orders Data
    order_data = []
    statuses = ['Completed', 'Pending', 'Shipped', 'Cancelled']
    
    for i in range(400):
        order_date = datetime.now() - timedelta(days=random.randint(0, 180))
        order_data.append({
            'order_id': f'O{i+3000}',
            'customer_id': f'C{random.randint(5000, 5199)}',
            'product': random.choice(products),
            'order_date': order_date,
            'status': random.choice(statuses),
            'total_amount': round(random.uniform(50, 5000), 2),
            'payment_method': random.choice(['Credit Card', 'PayPal', 'Bank Transfer'])
        })
    
    db[Config.MONGO_COLLECTION_ORDERS].insert_many(order_data)
    print(f"✅ Inserted {len(order_data)} order records")
    
    # Create indexes for better query performance
    db[Config.MONGO_COLLECTION_SALES].create_index([('date', -1)])
    db[Config.MONGO_COLLECTION_SALES].create_index([('product', 1)])
    db[Config.MONGO_COLLECTION_CUSTOMERS].create_index([('customer_id', 1)])
    db[Config.MONGO_COLLECTION_FEEDBACK].create_index([('date', -1)])
    db[Config.MONGO_COLLECTION_ORDERS].create_index([('order_date', -1)])
    
    print("\n🎉 Database setup complete!")
    print(f"📊 Collections created: {mongo_client.list_collections()}")

if __name__ == "__main__":
    setup_sample_data()
