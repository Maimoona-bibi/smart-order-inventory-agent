
from tools.inventory_tools import check_stock


def calculate_invoice(product_name: str, quantity: int):
    """
    Calculate an invoice only when requested stock is available.
    This function does not create an order or update inventory.
    """

    # First check product and stock availability
    stock_result = check_stock(product_name, quantity)

    # Handle invalid product or quantity
    if not stock_result["success"]:
        return stock_result

    # Do not prepare an invoice for unavailable stock
    if not stock_result["is_available"]:
        return {
            "success": False,
            "message": "Invoice cannot be prepared due to insufficient stock.",
            "product_name": stock_result["product_name"],
            "available_stock": stock_result["available_stock"],
            "requested_quantity": quantity
        }

    # Get product price
    unit_price = stock_result["unit_price_pkr"]

    # Calculate total amount
    total_amount = unit_price * quantity

    return {
        "success": True,
        "product_name": stock_result["product_name"],
        "quantity": quantity,
        "unit_price_pkr": unit_price,
        "total_amount_pkr": total_amount,
        "message": "Invoice calculated successfully."
    }
