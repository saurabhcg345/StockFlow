
import sqlite3

DB_NAME = "stockflow.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():

    with get_connection() as conn:

        conn.execute("PRAGMA foreign_keys = ON")

        # CATEGORIES
        conn.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL UNIQUE,
                description TEXT
            )
        """)

        # SUPPLIERS
        conn.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT,
                email TEXT,
                address TEXT
            )
        """)

        # PRODUCTS
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                sku TEXT UNIQUE,
                category_id INTEGER,
                unit TEXT DEFAULT 'Pieces',
                purchase_price REAL DEFAULT 0,
                selling_price REAL DEFAULT 0,
                current_stock INTEGER DEFAULT 0,
                reorder_level INTEGER DEFAULT 5,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (category_id)
                    REFERENCES categories(id)
            )
        """)

        # STOCK TRANSACTIONS
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                supplier_id INTEGER,
                transaction_type TEXT NOT NULL
                    CHECK(transaction_type IN ('Stock In', 'Stock Out')),
                quantity INTEGER NOT NULL,
                unit_price REAL DEFAULT 0,
                notes TEXT,
                transaction_date TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (product_id)
                    REFERENCES products(id),

                FOREIGN KEY (supplier_id)
                    REFERENCES suppliers(id)
            )
        """)
