
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database directory
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# SQLite database path

DB_PATH = DATA_DIR / "products.db"


def initialize_database():

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        # Enable foreign key constraints
        cursor.execute("PRAGMA foreign_keys = ON")

        # --------------------------------
        # 1. PRODUCTS TABLE
        # --------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (

                product_id INTEGER PRIMARY KEY AUTOINCREMENT,

                sku TEXT UNIQUE NOT NULL,

                product_name TEXT NOT NULL,

                category TEXT,

                product_family TEXT,

                variant TEXT,

                description TEXT,

                unit_price REAL NOT NULL CHECK(unit_price >= 0),

                currency TEXT DEFAULT 'INR',

                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # --------------------------------
        # 2. INVENTORY TABLE
        # --------------------------------

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inventory (

                inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,

                product_id INTEGER NOT NULL UNIQUE,

                quantity_available INTEGER NOT NULL
                    CHECK(quantity_available >= 0),

                reserved_quantity INTEGER DEFAULT 0
                    CHECK(reserved_quantity >= 0),

                reorder_level INTEGER DEFAULT 10,

                updated_at TEXT,

                FOREIGN KEY(product_id)
                    REFERENCES products(product_id)
            )
        """)

        # --------------------------------
        # 3. SAMPLE PRODUCTS
        # --------------------------------

        products = [

            (
                "MCU001",
                "32-bit ARM Microcontroller",
                "Microcontrollers",
                "32-bit ARM MCUs",
                "Cortex-M4",
                "32-bit ARM microcontroller with DSP capabilities",
                650.00,
                "INR"
            ),

            (
                "PM001",
                "Power Management IC",
                "Power Management",
                "Voltage Regulators",
                "Buck Converter",
                "Power management integrated circuit",
                350.00,
                "INR"
            ),

            (
                "SEN001",
                "Temperature Sensor",
                "Sensors",
                "Temperature Sensors",
                "Digital Sensor",
                "Digital temperature measurement sensor",
                220.00,
                "INR"
            ),

            (
                "CON001",
                "Wireless Connectivity Module",
                "Connectivity",
                "Wireless Modules",
                "WiFi Module",
                "Wireless connectivity module",
                850.00,
                "INR"
            )
        ]

        cursor.executemany("""
            INSERT OR IGNORE INTO products (
                sku,
                product_name,
                category,
                product_family,
                variant,
                description,
                unit_price,
                currency
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, products)

        # --------------------------------
        # 4. SAMPLE INVENTORY
        # --------------------------------

        inventory = [

            ("MCU001", 250, 20, 50),

            ("PM001", 120, 10, 30),

            ("SEN001", 15, 5, 25),

            ("CON001", 80, 10, 20)
        ]

        for sku, quantity, reserved, reorder in inventory:

            cursor.execute("""
                INSERT OR IGNORE INTO inventory (
                    product_id,
                    quantity_available,
                    reserved_quantity,
                    reorder_level,
                    updated_at
                )
                SELECT
                    product_id, ?, ?, ?, ?
                FROM products
                WHERE sku = ?
            """, (
                quantity,
                reserved,
                reorder,
                datetime.now(timezone.utc).isoformat(),
                sku
            ))

        connection.commit()

        print("SQLite database initialized successfully!")
        print(f"Database location: {DB_PATH}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
