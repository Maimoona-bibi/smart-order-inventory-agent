
from graph.state import OrderState
from database.db import get_connection


def verify_order(state: OrderState) -> dict:
    """
    Verification Agent

    Verifies order details, invoice calculations,
    and the actual order saved in the database.
    """

    order_id = state.get("order_id")
    customer_name = state.get("customer_name")
    product_name = state.get("product_name")
    quantity = state.get("quantity")

    stock_result = state.get("stock_result", {})
    invoice_result = state.get("invoice_result", {})
    order_result = state.get("order_result", {})

    checks = {}

    # Check 1: Stock availability
    checks["stock_available"] = (
        stock_result.get("success") is True
        and stock_result.get("is_available") is True
    )

    # Check 2: Invoice calculation
    invoice_valid = (
        invoice_result.get("success") is True
        and invoice_result.get("quantity") == quantity
        and invoice_result.get("product_name") == product_name
    )

    if invoice_valid:
        expected_total = (
            invoice_result.get("quantity")
            * invoice_result.get("unit_price_pkr")
        )

        invoice_valid = (
            expected_total == invoice_result.get("total_amount_pkr")
        )

    checks["invoice_valid"] = invoice_valid

    # Check 3: Order creation result
    checks["order_created"] = (
        order_result.get("success") is True
        and order_result.get("order_id") == order_id
    )

    # Check 4: Verify actual database record
    database_valid = False
    database_error = ""

    if order_id is not None:
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    o.order_id,
                    o.customer_name,
                    o.status,
                    o.total_amount_pkr,
                    oi.quantity,
                    oi.unit_price_pkr,
                    p.name AS product_name
                FROM orders o
                JOIN order_items oi
                    ON o.order_id = oi.order_id
                JOIN products p
                    ON oi.product_id = p.product_id
                WHERE o.order_id = ?
                """,
                (order_id,)
            )

            saved_order = cursor.fetchone()

            if saved_order:
                database_valid = (
                    saved_order["customer_name"] == customer_name
                    and saved_order["product_name"] == product_name
                    and saved_order["quantity"] == quantity
                    and saved_order["status"] == "PENDING"
                    and saved_order["total_amount_pkr"]
                    == invoice_result.get("total_amount_pkr")
                    and saved_order["unit_price_pkr"]
                    == invoice_result.get("unit_price_pkr")
                )

        except Exception as error:
            database_error = str(error)

        finally:
            connection.close()

    checks["database_record_valid"] = database_valid

    # Final verification
    verification_success = all(checks.values())

    verification_result = {
        "success": verification_success,
        "checks": checks,
        "message": (
            "Order verified successfully. Waiting for owner approval."
            if verification_success
            else "Order verification failed. Owner approval is not allowed."
        )
    }

    return {
        "verification_result": verification_result,
        "error": database_error if database_error else (
            "" if verification_success else "One or more verification checks failed."
        ),
        "final_message": verification_result["message"]
    }
