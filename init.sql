CREATE TABLE IF NOT EXISTS sales (
    order_id INTEGER PRIMARY KEY,
    date DATE NOT NULL,
    product TEXT NOT NULL,
    amount NUMERIC(12, 2) NOT NULL
);