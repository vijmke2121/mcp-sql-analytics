"""Run this once to create sample.db with realistic business data."""
import sqlite3

conn = sqlite3.connect("sample.db")
cur = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS customers (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    region      TEXT NOT NULL,
    segment     TEXT NOT NULL,
    joined_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    category    TEXT NOT NULL,
    unit_price  REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    order_date  TEXT NOT NULL,
    status      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    id          INTEGER PRIMARY KEY,
    order_id    INTEGER NOT NULL REFERENCES orders(id),
    product_id  INTEGER NOT NULL REFERENCES products(id),
    quantity    INTEGER NOT NULL,
    unit_price  REAL NOT NULL
);
""")

cur.executemany("INSERT INTO customers VALUES (?,?,?,?,?)", [
    (1, "Acme Corp",       "North",  "Enterprise", "2021-03-15"),
    (2, "BlueSky Ltd",     "South",  "Mid-Market", "2022-07-01"),
    (3, "Crestline Inc",   "East",   "SMB",        "2020-11-20"),
    (4, "Delta Systems",   "West",   "Enterprise", "2023-01-10"),
    (5, "Echo Analytics",  "North",  "Mid-Market", "2022-04-18"),
    (6, "Forte Retail",    "South",  "SMB",        "2021-09-05"),
    (7, "Granite Works",   "East",   "Enterprise", "2020-06-30"),
    (8, "Horizon Tech",    "West",   "Mid-Market", "2023-03-22"),
])

cur.executemany("INSERT INTO products VALUES (?,?,?,?)", [
    (1, "Analytics Pro",    "Software",  1200.00),
    (2, "Data Connector",   "Software",   450.00),
    (3, "Dashboard Suite",  "Software",   800.00),
    (4, "Cloud Storage 1TB","Cloud",      120.00),
    (5, "Support Premium",  "Services",   600.00),
    (6, "Training Bundle",  "Services",   350.00),
])

cur.executemany("INSERT INTO orders VALUES (?,?,?,?)", [
    (1,  1, "2024-01-05", "Completed"),
    (2,  2, "2024-01-12", "Completed"),
    (3,  3, "2024-02-01", "Completed"),
    (4,  1, "2024-02-14", "Completed"),
    (5,  4, "2024-03-03", "Completed"),
    (6,  5, "2024-03-18", "Completed"),
    (7,  6, "2024-04-07", "Completed"),
    (8,  7, "2024-04-22", "Completed"),
    (9,  8, "2024-05-10", "Completed"),
    (10, 1, "2024-05-30", "Completed"),
    (11, 2, "2024-06-15", "Completed"),
    (12, 4, "2024-07-01", "Completed"),
    (13, 3, "2024-07-19", "Cancelled"),
    (14, 5, "2024-08-05", "Completed"),
    (15, 7, "2024-08-20", "Completed"),
])

cur.executemany("INSERT INTO order_items VALUES (?,?,?,?,?)", [
    (1,  1,  1, 1, 1200.00),
    (2,  1,  5, 1,  600.00),
    (3,  2,  2, 2,  450.00),
    (4,  3,  3, 1,  800.00),
    (5,  3,  6, 1,  350.00),
    (6,  4,  4, 3,  120.00),
    (7,  5,  1, 2, 1200.00),
    (8,  5,  5, 1,  600.00),
    (9,  6,  3, 1,  800.00),
    (10, 7,  2, 1,  450.00),
    (11, 7,  6, 2,  350.00),
    (12, 8,  1, 1, 1200.00),
    (13, 9,  4, 5,  120.00),
    (14, 9,  2, 1,  450.00),
    (15, 10, 5, 2,  600.00),
    (16, 11, 3, 1,  800.00),
    (17, 12, 1, 3, 1200.00),
    (18, 13, 2, 1,  450.00),
    (19, 14, 6, 1,  350.00),
    (20, 15, 1, 1, 1200.00),
    (21, 15, 4, 2,  120.00),
])

conn.commit()
conn.close()
print("sample.db created with customers, products, orders, order_items.")
