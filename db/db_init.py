#!/usr/bin/env python3
"""
Database initialization script for AI Analyst ERP system.
Creates PostgreSQL database schema and populates with realistic test data.
"""

import os
import sys
from datetime import datetime, timedelta
from decimal import Decimal
import random
from faker import Faker
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Faker
fake = Faker(['de_DE', 'en_US'])

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'erp_test'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'password')
}

def create_database_connection():
    """Create database connection string and engine."""
    connection_string = f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    engine = create_engine(connection_string)
    return engine

def create_tables(engine):
    """Create all necessary tables for the ERP system."""
    
    create_tables_sql = """
    -- Drop existing tables if they exist (in correct order due to foreign keys)
    DROP TABLE IF EXISTS order_items CASCADE;
    DROP TABLE IF EXISTS orders CASCADE;
    DROP TABLE IF EXISTS products CASCADE;
    DROP TABLE IF EXISTS customers CASCADE;
    
    -- Create customers table
    CREATE TABLE customers (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        email VARCHAR(255) UNIQUE NOT NULL,
        phone VARCHAR(50),
        address TEXT,
        city VARCHAR(100),
        country VARCHAR(100),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create products table
    CREATE TABLE products (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        description TEXT,
        category VARCHAR(100) NOT NULL,
        price DECIMAL(10,2) NOT NULL,
        stock_quantity INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create orders table
    CREATE TABLE orders (
        id SERIAL PRIMARY KEY,
        customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
        order_date TIMESTAMP NOT NULL,
        status VARCHAR(50) DEFAULT 'pending',
        total_amount DECIMAL(10,2) NOT NULL,
        shipping_address TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create order_items table
    CREATE TABLE order_items (
        id SERIAL PRIMARY KEY,
        order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
        product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
        quantity INTEGER NOT NULL,
        unit_price DECIMAL(10,2) NOT NULL,
        total_price DECIMAL(10,2) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Create indexes for better performance
    CREATE INDEX idx_orders_customer_id ON orders(customer_id);
    CREATE INDEX idx_orders_order_date ON orders(order_date);
    CREATE INDEX idx_order_items_order_id ON order_items(order_id);
    CREATE INDEX idx_order_items_product_id ON order_items(product_id);
    CREATE INDEX idx_products_category ON products(category);
    """
    
    with engine.connect() as conn:
        conn.execute(text(create_tables_sql))
        conn.commit()
    
    print("✅ Database tables created successfully!")

def generate_test_data(engine):
    """Generate realistic test data for all tables."""
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Generate customers
        print("Generating customers...")
        customers_data = []
        for _ in range(100):
            customer = {
                'name': fake.company(),
                'email': fake.company_email(),
                'phone': fake.phone_number(),
                'address': fake.street_address(),
                'city': fake.city(),
                'country': fake.country(),
                'created_at': fake.date_time_between(start_date='-2y', end_date='now'),
                'updated_at': fake.date_time_between(start_date='-1y', end_date='now')
            }
            customers_data.append(customer)
        
        # Insert customers
        session.execute(text("""
            INSERT INTO customers (name, email, phone, address, city, country, created_at, updated_at)
            VALUES (:name, :email, :phone, :address, :city, :country, :created_at, :updated_at)
        """), customers_data)
        
        # Generate products
        print("Generating products...")
        categories = ['Electronics', 'Clothing', 'Books', 'Home & Garden', 'Sports', 'Automotive', 'Health', 'Toys']
        products_data = []
        
        for _ in range(200):
            category = random.choice(categories)
            product = {
                'name': fake.catch_phrase(),
                'description': fake.text(max_nb_chars=200),
                'category': category,
                'price': round(random.uniform(10.0, 1000.0), 2),
                'stock_quantity': random.randint(0, 500),
                'created_at': fake.date_time_between(start_date='-2y', end_date='now'),
                'updated_at': fake.date_time_between(start_date='-1y', end_date='now')
            }
            products_data.append(product)
        
        # Insert products
        session.execute(text("""
            INSERT INTO products (name, description, category, price, stock_quantity, created_at, updated_at)
            VALUES (:name, :description, :category, :price, :stock_quantity, :created_at, :updated_at)
        """), products_data)
        
        # Generate orders
        print("Generating orders...")
        order_statuses = ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']
        orders_data = []
        
        for _ in range(500):
            customer_id = random.randint(1, 100)
            order_date = fake.date_time_between(start_date='-1y', end_date='now')
            status = random.choices(order_statuses, weights=[10, 20, 30, 35, 5])[0]
            
            order = {
                'customer_id': customer_id,
                'order_date': order_date,
                'status': status,
                'total_amount': 0,  # Will be calculated after order items
                'shipping_address': fake.address(),
                'notes': fake.sentence() if random.random() > 0.7 else None,
                'created_at': order_date,
                'updated_at': order_date
            }
            orders_data.append(order)
        
        # Insert orders
        session.execute(text("""
            INSERT INTO orders (customer_id, order_date, status, total_amount, shipping_address, notes, created_at, updated_at)
            VALUES (:customer_id, :order_date, :status, :total_amount, :shipping_address, :notes, :created_at, :updated_at)
        """), orders_data)
        
        # Generate order items
        print("Generating order items...")
        order_items_data = []
        
        for order_id in range(1, 501):
            # Each order has 1-5 items
            num_items = random.randint(1, 5)
            order_total = 0
            
            for _ in range(num_items):
                product_id = random.randint(1, 200)
                quantity = random.randint(1, 10)
                
                # Get product price
                result = session.execute(text("SELECT price FROM products WHERE id = :product_id"), 
                                       {'product_id': product_id}).fetchone()
                if result:
                    unit_price = float(result[0])
                    total_price = unit_price * quantity
                    order_total += total_price
                    
                    order_item = {
                        'order_id': order_id,
                        'product_id': product_id,
                        'quantity': quantity,
                        'unit_price': unit_price,
                        'total_price': total_price,
                        'created_at': fake.date_time_between(start_date='-1y', end_date='now')
                    }
                    order_items_data.append(order_item)
            
            # Update order total
            session.execute(text("UPDATE orders SET total_amount = :total WHERE id = :order_id"), 
                          {'total': order_total, 'order_id': order_id})
        
        # Insert order items
        session.execute(text("""
            INSERT INTO order_items (order_id, product_id, quantity, unit_price, total_price, created_at)
            VALUES (:order_id, :product_id, :quantity, :unit_price, :total_price, :created_at)
        """), order_items_data)
        
        session.commit()
        print("✅ Test data generated successfully!")
        
        # Print summary
        result = session.execute(text("SELECT COUNT(*) FROM customers")).fetchone()
        print(f"📊 Generated {result[0]} customers")
        
        result = session.execute(text("SELECT COUNT(*) FROM products")).fetchone()
        print(f"📊 Generated {result[0]} products")
        
        result = session.execute(text("SELECT COUNT(*) FROM orders")).fetchone()
        print(f"📊 Generated {result[0]} orders")
        
        result = session.execute(text("SELECT COUNT(*) FROM order_items")).fetchone()
        print(f"📊 Generated {result[0]} order items")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error generating test data: {e}")
        raise
    finally:
        session.close()

def main():
    """Main function to initialize the database."""
    print("🚀 Starting AI Analyst ERP Database Initialization...")
    
    try:
        # Create database connection
        engine = create_database_connection()
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()")).fetchone()
            print(f"✅ Connected to PostgreSQL: {result[0]}")
        
        # Create tables
        create_tables(engine)
        
        # Generate test data
        generate_test_data(engine)
        
        print("🎉 Database initialization completed successfully!")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
