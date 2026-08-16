import sqlite3

conn = sqlite3.connect("example.db")
cursor = conn.cursor()

cursor.executescript("""
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    email TEXT UNIQUE,
    password_hash TEXT,
    phone_number TEXT,
    created_at TEXT
);

CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY,
    name TEXT,
    description TEXT,
    parent_category_id INTEGER
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name TEXT,
    description TEXT,
    price REAL,
    sku TEXT UNIQUE,
    stock_quantity INTEGER,
    category_id INTEGER,
    created_at TEXT,
    updated_at TEXT,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

CREATE TABLE shipping_addresses (
    address_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    address_line1 TEXT,
    address_line2 TEXT,
    city TEXT,
    state_province_region TEXT,
    postal_code TEXT,
    country TEXT,
    is_default INTEGER,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    order_date TEXT,
    status TEXT,
    total_amount REAL,
    shipping_address_id INTEGER,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (shipping_address_id) REFERENCES shipping_addresses(address_id)
);

CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    price_per_unit REAL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE reviews (
    review_id INTEGER PRIMARY KEY,
    product_id INTEGER,
    customer_id INTEGER,
    rating INTEGER,
    comment TEXT,
    review_date TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE payments (
    payment_id INTEGER PRIMARY KEY,
    order_id INTEGER,
    payment_date TEXT,
    payment_method TEXT,
    amount REAL,
    status TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);
""")

conn.commit()
conn.close()

print("example.db created successfully.")