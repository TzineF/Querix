CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(200) NOT NULL UNIQUE,
    country VARCHAR(60) NOT NULL,
    segment VARCHAR(20) NOT NULL,
    created_at DATE NOT NULL
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    category VARCHAR(40) NOT NULL,
    unit_price NUMERIC(10,2) NOT NULL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL
        REFERENCES customers(id),
    status VARCHAR(20) NOT NULL,
    order_date DATE NOT NULL,
    total_amount NUMERIC(12,2) NOT NULL,
    channel VARCHAR(20) NOT NULL
);


CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL
        REFERENCES orders(id),
    product_id INTEGER NOT NULL
        REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(10,2) NOT NULL,
    line_total NUMERIC(12,2) NOT NULL
);




CREATE INDEX ix_orders_order_date
ON orders (order_date);

CREATE INDEX ix_orders_customer
ON orders (customer_id);

CREATE INDEX ix_order_items_order
ON order_items (order_id);


CREATE VIEW monthly_revenue AS
SELECT
    date_trunc('month', order_date)::date AS month,
    COUNT(*) AS orders,
    SUM(total_amount) AS revenue
FROM orders
WHERE status NOT IN ('cancelled', 'returned')
GROUP BY 1;