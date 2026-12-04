
from graph.state import OrderState

from tools.inventory_tools import check_stock
from tools.invoice_tools import calculate_invoice
from tools.order_tools import create_order


def process_inventory_order(state: OrderState) -> dict:
    """
    Inventory & Order Agent

    Checks stock, calculates invoice,
    and creates a pending order.
    """

    customer_name = state.get("customer_name", "").strip()
    product_name = state.get("product_name", "").strip()
    quantity = state.get("quantity")

    # Step 1: Check stock availability
    stock_result = check_stock(product_name, quantity)

    if not stock_result.get("success"):
        return {
            "stock_result": stock_result,
            "error": stock_result.get("message", "Stock checking failed."),
            "final_message": "Unable to process the order."
        }

    if not stock_result.get("is_available"):
        return {
            "stock_result": stock_result,
            "error": stock_result.get("message"),
            "final_message": "Insufficient stock for this order."
        }

    # Step 2: Calculate invoice
    invoice_result = calculate_invoice(product_name, quantity)

    if not invoice_result.get("success"):
        return {
            "stock_result": stock_result,
            "invoice_result": invoice_result,
            "error": invoice_result.get("message", "Invoice calculation failed."),
            "final_message": "Unable to generate the invoice."
        }

    # Step 3: Create a pending order
    order_result = create_order(
        customer_name,
        product_name,
        quantity
    )

    if not order_result.get("success"):
        return {
            "stock_result": stock_result,
            "invoice_result": invoice_result,
            "order_result": order_result,
            "error": order_result.get("message", "Order creation failed."),
            "final_message": "Unable to create the order."
        }

    # Step 4: Return results to shared state
    return {
        "stock_result": stock_result,
        "invoice_result": invoice_result,
        "order_result": order_result,
        "order_id": order_result.get("order_id"),
        "error": "",
        "final_message": "Order created successfully and is waiting for verification."
    }
