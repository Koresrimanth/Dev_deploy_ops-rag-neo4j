import sqlite3
from pathlib import Path
# from mcp.server.fastmcp import fastMCP
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("product database server")

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "mcp_database" / "data" / "products.db"


from contextlib import contextmanager

@contextmanager
def get_db_connection():

    connection = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
    finally:
        connection.close()


@mcp.tool()
def get_product_details(sku:str)->dict:
    """
    retrieve complete product details using SKU product key
    """
    with get_db_connection() as connection:
        cursor = connection.execute(
            """
            SELECT *
            FROM products
            where sku=?

            """,(sku,)
        )
        product = cursor.fetchone()

        if not product:
            return {
                "success":False,
                "message":f"No products found for the {sku}"
            }
        return {
            "success":True,
            "message":dict(product)
        }

@mcp.tool()
def get_product_price(sku: str) -> dict:
    """
    Retrieve current product selling price.
    """

    with get_db_connection() as connection:

        cursor = connection.execute(
            """
            SELECT
                product_name,
                sku,
                unit_price,
                currency
            FROM products
            WHERE sku = ?
            """,
            (sku,)
        )

        product = cursor.fetchone()

        if not product:
            return {
                "success": False,
                "message": "Product not found"
            }

        return {
            "success": True,
            "product_name": product["product_name"],
            "sku": product["sku"],
            "price": product["unit_price"],
            "currency": product["currency"]
        }


# ---------------------------------------
# 5. TOOL: CHECK INVENTORY
# ---------------------------------------

@mcp.tool()
def check_inventory(sku: str) -> dict:
    """
    Check available and reserved product stock.
    """

    with get_db_connection() as connection:

        cursor = connection.execute(
            """
            SELECT
                p.sku,
                p.product_name,
                i.quantity_available,
                i.reserved_quantity,
                i.reorder_level,
                i.quantity_available - i.reserved_quantity
                    AS sellable_quantity
            FROM products p
            JOIN inventory i
                ON p.product_id = i.product_id
            WHERE p.sku = ?
            """,
            (sku,)
        )

        product = cursor.fetchone()

        if not product:
            return {
                "success": False,
                "message": "Product or inventory record not found"
            }

        return {
            "success": True,
            "sku": product["sku"],
            "product_name": product["product_name"],
            "total_quantity": product["quantity_available"],
            "reserved_quantity": product["reserved_quantity"],
            "available_quantity": product["sellable_quantity"],
            "reorder_level": product["reorder_level"],
            "low_stock": (
                product["sellable_quantity"]
                <= product["reorder_level"]
            )
        }


# ---------------------------------------
# 6. TOOL: SEARCH PRODUCTS
# ---------------------------------------

@mcp.tool()
def search_products(keyword: str) -> dict:
    """
    Search products by name, category, SKU or product family.
    """

    keyword = keyword.strip()

    if not keyword:
        return {
            "success": False,
            "message": "Search keyword cannot be empty"
        }

    search_term = f"%{keyword}%"

    with get_db_connection() as connection:

        cursor = connection.execute(
            """
            SELECT
                p.sku,
                p.product_name,
                p.category,
                p.product_family,
                p.variant,
                p.unit_price,
                p.currency,
                COALESCE(
                    i.quantity_available - i.reserved_quantity,
                    0
                ) AS available_quantity
            FROM products p
            LEFT JOIN inventory i
                ON p.product_id = i.product_id
            WHERE
                p.sku LIKE ?
                OR p.product_name LIKE ?
                OR p.category LIKE ?
                OR p.product_family LIKE ?
            ORDER BY p.product_name
            LIMIT 50
            """,
            (
                search_term,
                search_term,
                search_term,
                search_term
            )
        )

        products = [
            dict(row)
            for row in cursor.fetchall()
        ]

        return {
            "success": True,
            "count": len(products),
            "products": products
        }


# ---------------------------------------
# 7. START MCP SERVER
# ---------------------------------------

if __name__ == "__main__":

    mcp.run(transport="stdio")
