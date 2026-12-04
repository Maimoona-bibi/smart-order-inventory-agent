
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from graph.state import OrderState

from agents.request_planner import plan_order_request
from agents.inventory_order import process_inventory_order
from agents.verification import verify_order

from tools.order_tools import approve_order, reject_order


# ----------------------------------
# Step 1: Owner Approval Node
# ----------------------------------

def owner_approval(state: OrderState) -> dict:

    decision = interrupt({
        "message": "Order has been verified. Owner approval is required.",
        "order_id": state.get("order_id"),
        "customer_name": state.get("customer_name"),
        "product_name": state.get("product_name"),
        "quantity": state.get("quantity"),
        "total_amount_pkr": state.get("invoice_result", {}).get(
            "total_amount_pkr"
        ),
        "question": "Do you approve or reject this order?"
    })

    decision = str(decision).strip().upper()

    if decision not in ["APPROVE", "REJECT"]:
        return {
            "error": "Invalid owner decision. Use APPROVE or REJECT.",
            "final_message": "Invalid approval decision."
        }

    return {
        "owner_decision": decision
    }


# ----------------------------------
# Step 2: Approve Order Node
# ----------------------------------

def approve_order_node(state: OrderState) -> dict:

    result = approve_order(state["order_id"])

    return {
        "approval_result": result,
        "error": "" if result.get("success") else result.get("message", "Approval failed."),
        "final_message": result.get("message", "Approval process completed.")
    }


# ----------------------------------
# Step 3: Reject Order Node
# ----------------------------------

def reject_order_node(state: OrderState) -> dict:

    result = reject_order(state["order_id"])

    return {
        "approval_result": result,
        "error": "" if result.get("success") else result.get("message", "Rejection failed."),
        "final_message": result.get("message", "Rejection process completed.")
    }


# ----------------------------------
# Step 4: Routing Functions
# ----------------------------------

def route_after_planning(state: OrderState):

    if state.get("error"):
        return "end"

    return "inventory"


def route_after_inventory(state: OrderState):

    if state.get("error"):
        return "end"

    return "verification"


def route_after_verification(state: OrderState):

    verification = state.get("verification_result", {})

    if verification.get("success") is True:
        return "approval"

    return "end"


def route_after_approval(state: OrderState):

    if state.get("error"):
        return "end"

    decision = state.get("owner_decision")

    if decision == "APPROVE":
        return "approve"

    if decision == "REJECT":
        return "reject"

    return "end"


# ----------------------------------
# Step 5: Build LangGraph Workflow
# ----------------------------------

builder = StateGraph(OrderState)

# Add nodes
builder.add_node("planning", plan_order_request)
builder.add_node("inventory", process_inventory_order)
builder.add_node("verification", verify_order)
builder.add_node("owner_approval", owner_approval)
builder.add_node("approve_order", approve_order_node)
builder.add_node("reject_order", reject_order_node)

# Starting point
builder.add_edge(START, "planning")

# Planning -> Inventory
builder.add_conditional_edges(
    "planning",
    route_after_planning,
    {
        "inventory": "inventory",
        "end": END
    }
)

# Inventory -> Verification
builder.add_conditional_edges(
    "inventory",
    route_after_inventory,
    {
        "verification": "verification",
        "end": END
    }
)

# Verification -> Owner Approval
builder.add_conditional_edges(
    "verification",
    route_after_verification,
    {
        "approval": "owner_approval",
        "end": END
    }
)

# Owner decision -> Approve or Reject
builder.add_conditional_edges(
    "owner_approval",
    route_after_approval,
    {
        "approve": "approve_order",
        "reject": "reject_order",
        "end": END
    }
)

# Finish workflow
builder.add_edge("approve_order", END)
builder.add_edge("reject_order", END)


# ----------------------------------
# Step 6: Compile Workflow
# ----------------------------------

checkpointer = InMemorySaver()

workflow = builder.compile(
    checkpointer=checkpointer
)
