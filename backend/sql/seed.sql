INSERT INTO customers
(id, name, email, country, segment, created_at)
VALUES
(1, 'Rahim', 'rahim@example.com', 'Bangladesh',
 'consumer', '2025-01-10'),

(2, 'Karim', 'karim@example.com', 'Bangladesh',
 'business', '2025-02-15'),

(3, 'Alice', 'alice@example.com', 'Germany',
 'enterprise', '2025-03-20'),

(4, 'David', 'david@example.com', 'Canada',
 'consumer', '2025-04-12'),

(5, 'Sara', 'sara@example.com', 'Japan',
 'business', '2025-05-18');


INSERT INTO products
(id, name, category, unit_price)
VALUES
(1, 'Keyboard', 'Electronics', 80.00),
(2, 'Mouse', 'Electronics', 30.00),
(3, 'Monitor', 'Electronics', 200.00),
(4, 'SQL Cookbook', 'Books', 40.00),
(5, 'Desk Lamp', 'Home', 50.00);


INSERT INTO orders
(id, customer_id, status, order_date, total_amount, channel)
VALUES
(101, 1, 'delivered', '2026-01-10', 140.00, 'web'),
(102, 1, 'delivered', '2026-02-12', 200.00, 'mobile'),
(103, 2, 'delivered', '2026-02-15', 80.00, 'web'),
(104, 3, 'shipped', '2026-03-01', 400.00, 'store'),
(105, 4, 'cancelled', '2026-03-10', 50.00, 'web'),
(106, 2, 'delivered', '2026-03-15', 90.00, 'mobile'),
(107, 3, 'returned', '2026-03-20', 30.00, 'web');

INSERT INTO order_items
(id, order_id, product_id, quantity, unit_price, line_total)
VALUES
(1, 101, 1, 1, 80.00, 80.00),
(2, 101, 2, 2, 30.00, 60.00),
(3, 102, 3, 1, 200.00, 200.00),
(4, 103, 4, 2, 40.00, 80.00),
(5, 104, 3, 2, 200.00, 400.00),
(6, 105, 5, 1, 50.00, 50.00),
(7, 106, 4, 1, 40.00, 40.00),
(8, 106, 5, 1, 50.00, 50.00),
(9, 107, 2, 1, 30.00, 30.00);