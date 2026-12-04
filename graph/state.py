
from typing import TypedDict, Any


class OrderState(TypedDict, total=False):
    # Original customer request
    request_text: str

    # Details of the requested order
    customer_name: str
    product_name: str
    quantity: int

    # Planning Agent's output
    task_plan: list[str]

    # Inventory and Order Agent's output
    stock_result: dict[str, Any]
    invoice_result: dict[str, Any]
    order_result: dict[str, Any]
    order_id: int

    # Verification Agent's output
    verification_result: dict[str, Any]

    # Owner's decision
    owner_decision: str

    # Final order approval or rejection result
    approval_result: dict[str, Any]

    # Final response or error
    final_message: str
    error: str
