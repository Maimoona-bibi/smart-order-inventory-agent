
from database.db import get_connection


def check_stock(product_name: str, requested_quantity: int):
    """
    Check product availability and return its stock information.
    This function does NOT change the inventory.
    """

    # Validate product name
    if not product_name or not product_name.strip():
        return {
            "success": False,
            "message": "Product name is required."
        }

    # Validate requested quantity
    if (
        isinstance(requested_quantity, bool)
        or not isinstance(requested_quantity, int)
        or requested_quantity <= 0
    ):
        return {
            "success": False,
            "message": "Quantity must be a positive whole number."
        }

    connection = get_connection()

    try:
        product = connection.execute(
            """
            SELECT product_id, name, unit_price_pkr, stock_quantity
            FROM products
            WHERE LOWER(name) = LOWER(?)
            """,
            (product_name.strip(),)
        ).fetchone()

        # Product not found
        if product is None:
            return {
                "success": False,
                "message": f"{product_name} was not found."
            }

        available_stock = product["stock_quantity"]
        is_available = requested_quantity <= available_stock

        return {
            "success": True,
            "product_id": product["product_id"],
            "product_name": product["name"],
            "unit_price_pkr": product["unit_price_pkr"],
            "available_stock": available_stock,
            "requested_quantity": requested_quantity,
            "is_available": is_available,
            "message": (
                "Sufficient stock available."
                if is_available
                else "Insufficient stock available."
            )
        }

    finally:
        connection.close()
