PRAGMA foreign_keys = ON;
DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;    DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    country     TEXT
);
CREATE TABLE categories (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT UNIQUE NOT NULL
);
CREATE TABLE products (
    stock_code  TEXT PRIMARY KEY,
    description TEXT,
    category_id INTEGER REFERENCES categories(category_id)
);
CREATE TABLE orders (
    invoice_no   TEXT PRIMARY KEY,
    customer_id  INTEGER REFERENCES customers(customer_id),
    invoice_date TEXT NOT NULL,          -- ISO 8601
    is_cancelled INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE order_items (
    item_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT REFERENCES orders(invoice_no),
    stock_code TEXT REFERENCES products(stock_code),
    quantity   INTEGER NOT NULL,
    unit_price REAL    NOT NULL
);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_items_invoice   ON order_items(invoice_no);
CREATE INDEX idx_items_stock     ON order_items(stock_code);
