import sqlite3

conn = sqlite3.connect("example.db")
cursor = conn.cursor()

cursor.executescript("""
INSERT INTO categories VALUES
(1, 'Electronics', 'Electronic products', NULL),
(2, 'Books', 'Books and literature', NULL);

INSERT INTO customers VALUES
(1, 'John', 'Smith', 'john@example.com', 'hash1', '1111111111', '2026-01-10'),
(2, 'Alice', 'Brown', 'alice@example.com', 'hash2', '2222222222', '2026-01-15'),
(3, 'Bob', 'Wilson', 'bob@example.com', 'hash3', '3333333333', '2026-02-01');

INSERT INTO products VALUES
(1, 'Laptop', 'Gaming laptop', 1200.00, 'LAP001', 10, 1, '2026-01-01', '2026-01-01'),
(2, 'Headphones', 'Wireless headphones', 100.00, 'HP001', 25, 1, '2026-01-02', '2026-01-02'),
(3, 'Python Book', 'Python programming book', 50.00, 'BOOK001', 20, 2, '2026-01-03', '2026-01-03');

INSERT INTO shipping_addresses VALUES
(1, 1, '123 Main St', NULL, 'Bhubaneswar', 'Odisha', '751001', 'India', 1),
(2, 2, '456 Park St', NULL, 'Kanpur', 'Uttar Pradesh', '208001', 'India', 1),
(3, 3, '789 Lake St', NULL, 'Delhi', 'Delhi', '110001', 'India', 1);

INSERT INTO orders VALUES
(1, 1, '2026-03-01', 'delivered', 1300.00, 1),
(2, 1, '2026-03-05', 'delivered', 100.00, 1),
(3, 1, '2026-03-10', 'shipped', 50.00, 1),
(4, 2, '2026-03-02', 'delivered', 1200.00, 2),
(5, 2, '2026-03-08', 'delivered', 100.00, 2),
(6, 3, '2026-03-04', 'delivered', 50.00, 3);

INSERT INTO order_items VALUES
(1, 1, 1, 1, 1200.00),
(2, 1, 2, 1, 100.00),
(3, 2, 2, 1, 100.00),
(4, 3, 3, 1, 50.00),
(5, 4, 1, 1, 1200.00),
(6, 5, 2, 1, 100.00),
(7, 6, 3, 1, 50.00);

INSERT INTO reviews VALUES
(1, 1, 1, 5, 'Excellent laptop', '2026-03-11'),
(2, 2, 2, 4, 'Good headphones', '2026-03-12'),
(3, 3, 3, 5, 'Great book', '2026-03-13');

INSERT INTO payments VALUES
(1, 1, '2026-03-01', 'credit_card', 1300.00, 'completed'),
(2, 2, '2026-03-05', 'paypal', 100.00, 'completed'),
(3, 3, '2026-03-10', 'credit_card', 50.00, 'completed'),
(4, 4, '2026-03-02', 'credit_card', 1200.00, 'completed'),
(5, 5, '2026-03-08', 'paypal', 100.00, 'completed'),
(6, 6, '2026-03-04', 'credit_card', 50.00, 'completed');
""")

conn.commit()
conn.close()

print("Sample data inserted successfully.")