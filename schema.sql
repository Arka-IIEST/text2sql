CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    city TEXT,
    signup_date DATE NOT NULL
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    order_date DATE NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('delivered','cancelled','returned')),
    total_amount NUMERIC(10,2) NOT NULL
);

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(id),
    amount NUMERIC(10,2) NOT NULL,
    method TEXT CHECK (method IN ('upi','card','netbanking','cod')),
    paid_at TIMESTAMP NOT NULL
);

-- read-only user for the app (safety layer #1)
CREATE ROLE readonly_user LOGIN PASSWORD 'readonly';
GRANT CONNECT ON DATABASE shop TO readonly_user;
GRANT USAGE ON SCHEMA public TO readonly_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
ALTER ROLE readonly_user SET statement_timeout = '5s';