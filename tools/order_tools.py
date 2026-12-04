
from database.db import get_connection
from tools.invoice_tools import calculate_invoice


def create_order(
    customer_name: str,
    product_name: str,
    quantity: int
):
    """
    Create a pending order and save its invoice details.
    Inventory will NOT be updated at this stage.
    """

    # Validate customer name
    if not customer_name or not customer_name.strip():
        return {
            "success": False,
            "message": "Customer name is required."
        }

    # First calculate invoice and check stock
    invoice = calculate_invoice(product_name, quantity)

    if not invoice["success"]:
        return invoice

    connection = get_connection()

    try:
        # Start a database transaction
        connection.execute("BEGIN IMMEDIATE")

        # Retrieve latest product information
        product = connection.execute(
            """
            SELECT product_id, name, unit_price_pkr, stock_quantity
            FROM products
            WHERE LOWER(name) = LOWER(?)
            """,
            (product_name.strip(),)
        ).fetchone()

        if product is None:
            connection.rollback()
            return {
                "success": False,
                "message": "Product no longer exists."
            }

        # Recheck stock before creating the order
        if quantity > product["stock_quantity"]:
            connection.rollback()
            return {
                "success": False,
                "message": "Stock changed. Please check availability again."
            }

        # Use the current database price
        unit_price = product["unit_price_pkr"]
        total_amount = unit_price * quantity

        # Save order with PENDING status
        cursor = connection.execute(
            """
            INSERT INTO orders
            (customer_name, status, total_amount_pkr)
            VALUES (?, 'PENDING', ?)
            """,
            (customer_name.strip(), total_amount)
        )

        order_id = cursor.lastrowid

        # Save individual order item
        connection.execute(
            """
            INSERT INTO order_items
            (order_id, product_id, quantity, unit_price_pkr)
            VALUES (?, ?, ?, ?)
            """,
            (
                order_id,
                product["product_id"],
                quantity,
                unit_price
            )
        )

        # Save changes
        connection.commit()

        return {
            "success": True,
            "order_id": order_id,
            "customer_name": customer_name.strip(),
            "product_name": product["name"],
            "quantity": quantity,
            "unit_price_pkr": unit_price,
            "total_amount_pkr": total_amount,
            "status": "PENDING",
            "message": "Order created successfully. Waiting for owner approval."
        }

    except Exception as error:
        connection.rollback()
        return {
            "success": False,
            "message": f"Order creation failed: {error}"
        }

    finally:
        connection.close()

def approve_order(order_id: int):
    """
    Approve a pending order and update inventory safely.
    An order can only be approved once.
    """

    connection = get_connection()

    try:
        # Lock the database for this transaction
        connection.execute("BEGIN IMMEDIATE")

        # Find the order
        order = connection.execute(
            """
            SELECT order_id, status
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,)
        ).fetchone()

        if order is None:
            connection.rollback()
            return {
                "success": False,
                "message": "Order not found."
            }

        if order["status"] != "PENDING":
            connection.rollback()
            return {
                "success": False,
                "message": f"Order is already {order['status']}."
            }

        # Get all products belonging to this order
        items = connection.execute(
            """
            SELECT
                oi.product_id,
                oi.quantity,
                p.name,
                p.stock_quantity
            FROM order_items AS oi
            JOIN products AS p
                ON oi.product_id = p.product_id
            WHERE oi.order_id = ?
            """,
            (order_id,)
        ).fetchall()

        if not items:
            connection.rollback()
            return {
                "success": False,
                "message": "Order has no items."
            }

        # Check all items before updating any stock
        for item in items:
            if item["quantity"] > item["stock_quantity"]:
                connection.rollback()
                return {
                    "success": False,
                    "message": (
                        f"Insufficient stock for {item['name']}."
                    )
                }

        updated_products = []

        # Update inventory
        for item in items:

            cursor = connection.execute(
                """
                UPDATE products
                SET stock_quantity = stock_quantity - ?
                WHERE product_id = ?
                  AND stock_quantity >= ?
                """,
                (
                    item["quantity"],
                    item["product_id"],
                    item["quantity"]
                )
            )

            if cursor.rowcount != 1:
                connection.rollback()
                return {
                    "success": False,
                    "message": "Stock update failed. Please retry."
                }

            updated_products.append({
                "product_name": item["name"],
                "remaining_stock": (
                    item["stock_quantity"] - item["quantity"]
                )
            })

        # Update order status
        connection.execute(
            """
            UPDATE orders
            SET status = 'APPROVED'
            WHERE order_id = ?
              AND status = 'PENDING'
            """,
            (order_id,)
        )

        connection.commit()

        return {
            "success": True,
            "order_id": order_id,
            "status": "APPROVED",
            "updated_products": updated_products,
            "message": "Order approved and inventory updated."
        }

    except Exception as error:
        connection.rollback()
        return {
            "success": False,
            "message": f"Approval failed: {error}"
        }

    finally:
        connection.close()


def reject_order(order_id: int):
    """
    Reject a pending order without changing inventory.
    """

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        order = connection.execute(
            """
            SELECT order_id, status
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,)
        ).fetchone()

        if order is None:
            connection.rollback()
            return {
                "success": False,
                "message": "Order not found."
            }

        if order["status"] != "PENDING":
            connection.rollback()
            return {
                "success": False,
                "message": f"Order is already {order['status']}."
            }

        connection.execute(
            """
            UPDATE orders
            SET status = 'REJECTED'
            WHERE order_id = ?
              AND status = 'PENDING'
            """,
            (order_id,)
        )

        connection.commit()

        return {
            "success": True,
            "order_id": order_id,
            "status": "REJECTED",
            "message": "Order rejected. Inventory remains unchanged."
        }

    except Exception as error:
        connection.rollback()
        return {
            "success": False,
            "message": f"Rejection failed: {error}"
        }

    finally:
        connection.close()
