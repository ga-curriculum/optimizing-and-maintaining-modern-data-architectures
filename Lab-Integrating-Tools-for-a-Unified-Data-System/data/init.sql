-- =============================================================
-- Lab: Integrating Tools for a Unified Data System
-- Module 15 — Optimizing and Maintaining Modern Data Architectures
-- Database Management with AI Integration | General Assembly
-- =============================================================
-- This script creates and populates the unified schema.
-- It is executed automatically when the postgres_db container
-- first starts (mounted at /docker-entrypoint-initdb.d/init.sql).
-- To re-run manually:
--   docker compose exec postgres_db psql -U dbuser -d ecommerce \
--     -f /docker-entrypoint-initdb.d/init.sql
-- =============================================================

-- Create a dedicated schema for this lab
CREATE SCHEMA IF NOT EXISTS unified;

-- Drop tables if they already exist (safe re-run)
DROP TABLE IF EXISTS unified.order_items CASCADE;
DROP TABLE IF EXISTS unified.orders      CASCADE;
DROP TABLE IF EXISTS unified.products    CASCADE;
DROP TABLE IF EXISTS unified.customers   CASCADE;

-- -------------------------------------------------------------
-- 1. CUSTOMERS
-- -------------------------------------------------------------
CREATE TABLE unified.customers (
    id            SERIAL PRIMARY KEY,
    first_name    VARCHAR(80)  NOT NULL,
    last_name     VARCHAR(80)  NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    country       VARCHAR(60)  NOT NULL,
    signup_date   DATE         NOT NULL DEFAULT CURRENT_DATE,
    loyalty_tier  VARCHAR(20)  CHECK (loyalty_tier IN ('bronze','silver','gold','platinum'))
                               DEFAULT 'bronze'
);

-- -------------------------------------------------------------
-- 2. PRODUCTS
-- -------------------------------------------------------------
CREATE TABLE unified.products (
    id            SERIAL PRIMARY KEY,
    name          VARCHAR(150) NOT NULL,
    category      VARCHAR(80)  NOT NULL,
    unit_price    NUMERIC(10,2) NOT NULL CHECK (unit_price > 0),
    stock_qty     INTEGER       NOT NULL DEFAULT 0,
    is_active     BOOLEAN       NOT NULL DEFAULT TRUE
);

-- -------------------------------------------------------------
-- 3. ORDERS
-- -------------------------------------------------------------
CREATE TABLE unified.orders (
    id            SERIAL PRIMARY KEY,
    customer_id   INTEGER NOT NULL REFERENCES unified.customers(id) ON DELETE CASCADE,
    status        VARCHAR(30) NOT NULL
                  CHECK (status IN ('pending','confirmed','shipped','delivered','cancelled','refunded')),
    total_amount  NUMERIC(12,2),
    order_date    TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    shipped_at    TIMESTAMPTZ,
    notes         TEXT
);

-- -------------------------------------------------------------
-- 4. ORDER ITEMS
-- -------------------------------------------------------------
CREATE TABLE unified.order_items (
    id          SERIAL PRIMARY KEY,
    order_id    INTEGER NOT NULL REFERENCES unified.orders(id) ON DELETE CASCADE,
    product_id  INTEGER NOT NULL REFERENCES unified.products(id),
    quantity    INTEGER       NOT NULL CHECK (quantity > 0),
    unit_price  NUMERIC(10,2) NOT NULL CHECK (unit_price > 0)
);

-- =============================================================
-- SEED DATA
-- =============================================================

-- -------------------------------------------------------------
-- Customers (10 rows — diverse names, countries, tiers)
-- -------------------------------------------------------------
INSERT INTO unified.customers (first_name, last_name, email, country, signup_date, loyalty_tier) VALUES
    ('Amara',     'Okonkwo',    'amara.okonkwo@example.com',    'Nigeria',        '2022-03-15', 'gold'),
    ('Hiroshi',   'Tanaka',     'hiroshi.tanaka@example.com',   'Japan',          '2021-11-02', 'platinum'),
    ('Sofia',     'Reyes',      'sofia.reyes@example.com',      'Mexico',         '2023-01-20', 'silver'),
    ('James',     'Whitfield',  'james.whitfield@example.com',  'United States',  '2020-07-08', 'platinum'),
    ('Lena',      'Bergstrom',  'lena.bergstrom@example.com',   'Sweden',         '2022-09-30', 'gold'),
    ('Priya',     'Sharma',     'priya.sharma@example.com',     'India',          '2023-05-14', 'bronze'),
    ('Carlos',    'Mendes',     'carlos.mendes@example.com',    'Brazil',         '2021-04-27', 'silver'),
    ('Fatima',    'Al-Hassan',  'fatima.alhassan@example.com',  'UAE',            '2022-12-01', 'gold'),
    ('Tomasz',    'Wiśniewski', 'tomasz.wisniewski@example.com','Poland',         '2023-08-09', 'bronze'),
    ('Yuna',      'Park',       'yuna.park@example.com',        'South Korea',    '2021-06-18', 'silver');

-- -------------------------------------------------------------
-- Products (15 rows — varied categories, price points)
-- -------------------------------------------------------------
INSERT INTO unified.products (name, category, unit_price, stock_qty, is_active) VALUES
    ('Wireless Noise-Canceling Headphones', 'Electronics',    249.99, 120, TRUE),
    ('Mechanical Keyboard — TKL',           'Electronics',    149.00,  85, TRUE),
    ('USB-C Hub 7-in-1',                    'Electronics',     49.95, 300, TRUE),
    ('Ergonomic Office Chair',              'Furniture',      599.00,  40, TRUE),
    ('Standing Desk Converter',             'Furniture',      329.00,  55, TRUE),
    ('Yoga Mat — Premium',                  'Fitness',         39.99, 200, TRUE),
    ('Resistance Band Set (5 levels)',      'Fitness',         24.99, 450, TRUE),
    ('Stainless Steel Water Bottle 1L',     'Lifestyle',       29.95, 600, TRUE),
    ('Python Programming — Complete Guide', 'Books',           44.99,  90, TRUE),
    ('Data Engineering Fundamentals',       'Books',           54.99,  75, TRUE),
    ('Organic Coffee Blend — 500g',         'Food & Drink',    18.50, 800, TRUE),
    ('Premium Green Tea Sampler',           'Food & Drink',    22.00, 400, TRUE),
    ('Leather Laptop Sleeve 15"',           'Accessories',     59.99, 180, TRUE),
    ('Bamboo Desk Organizer',               'Accessories',     34.00, 250, TRUE),
    ('Webcam 4K — Ring Light Included',     'Electronics',    119.00,  60, FALSE);

-- -------------------------------------------------------------
-- Orders (25 rows — spread across customers, statuses, dates)
-- -------------------------------------------------------------
INSERT INTO unified.orders (customer_id, status, total_amount, order_date, shipped_at, notes) VALUES
    (1,  'delivered',  299.98, NOW() - INTERVAL '45 days',  NOW() - INTERVAL '43 days', NULL),
    (2,  'delivered',  448.99, NOW() - INTERVAL '38 days',  NOW() - INTERVAL '36 days', 'Gift wrap requested'),
    (3,  'delivered',   79.94, NOW() - INTERVAL '30 days',  NOW() - INTERVAL '28 days', NULL),
    (4,  'shipped',    898.00, NOW() - INTERVAL '10 days',  NOW() - INTERVAL '8 days',  'Express delivery'),
    (5,  'confirmed',  329.00, NOW() - INTERVAL '5 days',   NULL,                       NULL),
    (6,  'pending',     64.98, NOW() - INTERVAL '2 days',   NULL,                       NULL),
    (7,  'delivered',  174.00, NOW() - INTERVAL '60 days',  NOW() - INTERVAL '57 days', NULL),
    (8,  'cancelled',  249.99, NOW() - INTERVAL '20 days',  NULL,                       'Customer requested cancellation'),
    (9,  'delivered',   44.99, NOW() - INTERVAL '55 days',  NOW() - INTERVAL '53 days', NULL),
    (10, 'shipped',    149.00, NOW() - INTERVAL '7 days',   NOW() - INTERVAL '5 days',  NULL),
    (1,  'delivered',  549.00, NOW() - INTERVAL '90 days',  NOW() - INTERVAL '88 days', NULL),
    (2,  'refunded',   49.95, NOW() - INTERVAL '25 days',   NULL,                       'Item arrived damaged'),
    (3,  'confirmed',  599.00, NOW() - INTERVAL '3 days',   NULL,                       NULL),
    (4,  'delivered',  299.99, NOW() - INTERVAL '120 days', NOW() - INTERVAL '118 days',NULL),
    (5,  'delivered',  107.99, NOW() - INTERVAL '15 days',  NOW() - INTERVAL '13 days', NULL),
    (6,  'shipped',     54.99, NOW() - INTERVAL '6 days',   NOW() - INTERVAL '4 days',  NULL),
    (7,  'pending',     93.99, NOW() - INTERVAL '1 day',    NULL,                       NULL),
    (8,  'delivered',  668.00, NOW() - INTERVAL '40 days',  NOW() - INTERVAL '38 days', 'Large order — requires signature'),
    (9,  'delivered',   29.95, NOW() - INTERVAL '70 days',  NOW() - INTERVAL '68 days', NULL),
    (10, 'confirmed',  273.99, NOW() - INTERVAL '4 days',   NULL,                       NULL),
    (1,  'delivered',  108.00, NOW() - INTERVAL '8 days',   NOW() - INTERVAL '6 days',  NULL),
    (2,  'delivered',   69.99, NOW() - INTERVAL '11 days',  NOW() - INTERVAL '9 days',  NULL),
    (3,  'pending',    249.99, NOW() - INTERVAL '1 day',    NULL,                       NULL),
    (4,  'shipped',    384.98, NOW() - INTERVAL '9 days',   NOW() - INTERVAL '7 days',  NULL),
    (5,  'delivered',   63.99, NOW() - INTERVAL '50 days',  NOW() - INTERVAL '48 days', NULL);

-- -------------------------------------------------------------
-- Order Items (50 rows — 2 items per order on average)
-- Note: unit_price at time of order may differ from current product price
-- -------------------------------------------------------------
INSERT INTO unified.order_items (order_id, product_id, quantity, unit_price) VALUES
    -- Order 1
    (1,  1, 1, 249.99), (1,  7, 2,  24.99),
    -- Order 2
    (2,  2, 1, 149.00), (2,  3, 1,  49.95), (2, 13, 1, 59.99),
    -- Order 3
    (3,  6, 1,  39.99), (3,  7, 1,  24.99), (3, 11, 1, 18.50),
    -- Order 4
    (4,  4, 1, 599.00), (4,  5, 1, 329.00),
    -- Order 5
    (5,  5, 1, 329.00),
    -- Order 6
    (6,  8, 2,  29.95), (6,  7, 1,  24.99),
    -- Order 7
    (7,  2, 1, 149.00), (7, 14, 1,  34.00),
    -- Order 8
    (8,  1, 1, 249.99),
    -- Order 9
    (9,  9, 1,  44.99),
    -- Order 10
    (10, 2, 1, 149.00),
    -- Order 11
    (11, 4, 1, 599.00),
    -- Order 12
    (12, 3, 1,  49.95),
    -- Order 13
    (13, 4, 1, 599.00),
    -- Order 14
    (14, 1, 1, 249.99), (14, 12, 2, 22.00),
    -- Order 15
    (15, 6, 1,  39.99), (15, 8, 1,  29.95), (15, 11, 2, 18.50),
    -- Order 16
    (16, 10, 1, 54.99),
    -- Order 17
    (17,  7, 2, 24.99), (17, 11, 1, 18.50), (17, 14, 1, 34.00),
    -- Order 18
    (18,  4, 1, 599.00), (18, 14, 2, 34.00),
    -- Order 19
    (19,  8, 1, 29.95),
    -- Order 20
    (20,  9, 1, 44.99), (20, 10, 1, 54.99), (20, 13, 1, 59.99), (20, 12, 1, 22.00),
    -- Order 21
    (21, 12, 2, 22.00), (21, 11, 1, 18.50), (21, 14, 1, 34.00),
    -- Order 22
    (22,  7, 2, 24.99), (22, 11, 1, 18.50),
    -- Order 23
    (23,  1, 1, 249.99),
    -- Order 24
    (24,  1, 1, 249.99), (24,  3, 1, 49.95), (24,  6, 1, 39.99), (24,  7, 1, 24.99),
    -- Order 25
    (25,  7, 2, 24.99), (25, 11, 1, 18.50);

-- =============================================================
-- UPDATE order totals to match the items (data consistency)
-- =============================================================
UPDATE unified.orders o
SET total_amount = (
    SELECT SUM(oi.quantity * oi.unit_price)
    FROM unified.order_items oi
    WHERE oi.order_id = o.id
)
WHERE EXISTS (
    SELECT 1 FROM unified.order_items oi WHERE oi.order_id = o.id
);

-- =============================================================
-- VERIFICATION
-- =============================================================
-- Run these queries to confirm the seed data loaded correctly:
--
-- SELECT COUNT(*) FROM unified.customers;     -- should be 10
-- SELECT COUNT(*) FROM unified.products;      -- should be 15
-- SELECT COUNT(*) FROM unified.orders;        -- should be 25
-- SELECT COUNT(*) FROM unified.order_items;   -- should be 50
-- =============================================================
