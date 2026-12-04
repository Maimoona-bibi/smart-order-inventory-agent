
import uuid

from langgraph.types import Command

from graph.workflow import workflow
from tools.inventory_tools import check_stock


def test_approval_workflow(test_database):

    config = {
        "configurable": {
            "thread_id": f"pytest-approve-{uuid.uuid4()}"
        }
    }

    initial_state = {
        "request_text": "Ali wants to order 2 Black Shirts.",
        "customer_name": "Ali",
        "product_name": "Black Shirt",
        "quantity": 2,
        "error": ""
    }

    # Start workflow
    result = workflow.invoke(initial_state, config)

    # Workflow should pause for owner approval
    assert "__interrupt__" in result

    # Verification agent should succeed
    assert result["verification_result"]["success"] is True

    # Resume workflow with approval
    final_result = workflow.invoke(
        Command(resume="APPROVE"),
        config
    )

    assert final_result["owner_decision"] == "APPROVE"
    assert final_result["approval_result"]["success"] is True
    assert final_result["approval_result"]["status"] == "APPROVED"

    # Stock should decrease from 12 to 10
    stock = check_stock("Black Shirt", 1)

    assert stock["available_stock"] == 10


def test_rejection_workflow(test_database):

    config = {
        "configurable": {
            "thread_id": f"pytest-reject-{uuid.uuid4()}"
        }
    }

    initial_state = {
        "request_text": "Sara wants to order 1 Black Shirt.",
        "customer_name": "Sara",
        "product_name": "Black Shirt",
        "quantity": 1,
        "error": ""
    }

    # Start workflow
    result = workflow.invoke(initial_state, config)

    # Workflow should pause for owner approval
    assert "__interrupt__" in result

    # Verification agent should succeed
    assert result["verification_result"]["success"] is True

    # Resume workflow with rejection
    final_result = workflow.invoke(
        Command(resume="REJECT"),
        config
    )

    assert final_result["owner_decision"] == "REJECT"
    assert final_result["approval_result"]["success"] is True
    assert final_result["approval_result"]["status"] == "REJECTED"

    # Stock should remain unchanged at 12
    stock = check_stock("Black Shirt", 1)

    assert stock["available_stock"] == 12
