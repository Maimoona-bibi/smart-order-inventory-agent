
from pathlib import Path
import sqlite3


# Project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# SQLite database file
DB_PATH = DATA_DIR / "business.db"


def get_connection():
    """Create and return a database connection."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    # Enable foreign key checking
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def init_db():
    """Create all required database tables."""

    connection = get_connection()

    try:
        # Products table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                category TEXT,
                unit_price_pkr INTEGER NOT NULL
                    CHECK (unit_price_pkr >= 0),
                stock_quantity INTEGER NOT NULL
                    CHECK (stock_quantity >= 0)
            )
        """)

        # Orders table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT,
                status TEXT NOT NULL DEFAULT 'PENDING'
                    CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED')),
                total_amount_pkr INTEGER NOT NULL DEFAULT 0
                    CHECK (total_amount_pkr >= 0),
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Order items table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS order_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                unit_price_pkr INTEGER NOT NULL CHECK (unit_price_pkr >= 0),

                FOREIGN KEY (order_id)
                    REFERENCES orders(order_id),

                FOREIGN KEY (product_id)
                    REFERENCES products(product_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()


def seed_products():
    """Insert sample products without creating duplicates."""

    sample_products = [
        ("Black Shirt", "Clothing", 1500, 12),
        ("White Shirt", "Clothing", 1200, 8),
        ("Denim Jeans", "Clothing", 2500, 4)
    ]

    connection = get_connection()

    try:
        connection.executemany("""
            INSERT OR IGNORE INTO products
            (name, category, unit_price_pkr, stock_quantity)
            VALUES (?, ?, ?, ?)
        """, sample_products)

        connection.commit()

    finally:
        connection.close()


def get_products():
    """Retrieve all available products."""

    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT *
            FROM products
            ORDER BY product_id
        """).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()


if __name__ == "__main__":

    init_db()
    seed_products()

    print("\nDatabase initialized successfully!")
    print(f"Database location: {DB_PATH}")

    print("\nSAMPLE PRODUCTS")
    print("-" * 50)

    for product in get_products():

        print(
            f"{product['name']} | "
            f"Rs. {product['unit_price_pkr']:,} | "
            f"Stock: {product['stock_quantity']}"
        )
