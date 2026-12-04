
from graph.state import OrderState

from database.db import get_products
from tools.llm_client import extract_order_details


def plan_order_request(state: OrderState) -> dict:
    """
    Request & Planning Agent

    Uses Groq LLM to understand natural-language
    order requests when structured details are missing.

    Then validates the extracted order information
    and prepares a task plan for the next agent.
    """

    customer_name = state.get("customer_name", "")
    product_name = state.get("product_name", "")
    quantity = state.get("quantity")

    request_text = state.get("request_text", "")

    # Check whether the request needs AI extraction
    details_missing = (
        not isinstance(customer_name, str)
        or not customer_name.strip()
        or not isinstance(product_name, str)
        or not product_name.strip()
        or quantity is None
    )

    # Extract order information using Groq
    if isinstance(request_text, str) and request_text.strip() and details_missing:

        try:
            # Get actual products from the database
            products = get_products()

            available_products = [
                product["name"] for product in products
            ]

            if not available_products:
                return {
                    "error": "No products are available in inventory.",
                    "final_message": "Inventory is currently empty."
                }

            # Ask Groq to understand the customer request
            extracted = extract_order_details(
                request_text,
                available_products
            )

        except Exception as error:
            return {
                "error": f"AI request extraction failed: {error}",
                "final_message": (
                    "Unable to understand the order request. "
                    "Please try again."
                )
            }

        # Confirm that the message is actually an order request
        if not extracted["is_order_request"]:
            return {
                "error": "The message is not an order request.",
                "final_message": "Please provide a valid order request."
            }

        # Use AI-extracted details
        customer_name = extracted["customer_name"]
        product_name = extracted["product_name"]
        quantity = extracted["quantity"]

    # Validate customer name
    if not isinstance(customer_name, str) or not customer_name.strip():
        return {
            "error": "Customer name is missing.",
            "final_message": "Please provide the customer's name."
        }

    customer_name = customer_name.strip()

    # Validate product name
    if not isinstance(product_name, str) or not product_name.strip():
        return {
            "error": "Product name is missing or not recognized.",
            "final_message": "Please provide a valid inventory product."
        }

    product_name = product_name.strip()

    # Validate quantity
    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity <= 0
    ):
        return {
            "error": "Invalid order quantity.",
            "final_message": "Please provide a valid positive quantity."
        }

    # Prepare the order processing plan
    task_plan = [
        "Understand and validate customer order details.",
        "Check product availability and stock.",
        "Calculate the order invoice.",
        "Create a pending order.",
        "Verify the order details.",
        "Wait for owner approval."
    ]

    return {
        "customer_name": customer_name,
        "product_name": product_name,
        "quantity": quantity,
        "task_plan": task_plan,
        "error": "",
        "final_message": "Order request successfully planned."
    }
