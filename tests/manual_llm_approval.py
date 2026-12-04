
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from langgraph.types import Command

import database.db as database


def main():

    # Create a separate temporary database
    with TemporaryDirectory(prefix="smart_order_approval_") as temp_dir:

        temp_path = Path(temp_dir)

        database.DATA_DIR = temp_path
        database.DB_PATH = temp_path / "business_test.db"

        database.init_db()
        database.seed_products()

        # Import workflow after database configuration
        from graph.workflow import workflow

        config = {
            "configurable": {
                "thread_id": f"natural-approval-{uuid4()}"
            }
        }

        # Only natural-language request
        initial_state = {
            "request_text": "Ali wants to order 2 Black Shirts.",
            "error": ""
        }

        print("\n======================================")
        print(" NATURAL LANGUAGE APPROVAL TEST")
        print("======================================")

        result = workflow.invoke(initial_state, config)

        if "__interrupt__" not in result:
            raise RuntimeError(
                f"Workflow did not reach approval: {result}"
            )

        print("\n1. AI EXTRACTED ORDER DETAILS")
        print("--------------------------------------")
        print("Customer:", result["customer_name"])
        print("Product:", result["product_name"])
        print("Quantity:", result["quantity"])

        assert result["customer_name"] == "Ali"
        assert result["product_name"] == "Black Shirt"
        assert result["quantity"] == 2

        print("\n2. VERIFICATION")
        print("--------------------------------------")
        print(result["verification_result"])

        assert result["verification_result"]["success"] is True

        print("\n3. OWNER DECISION: APPROVE")
        print("--------------------------------------")

        final_result = workflow.invoke(
            Command(resume="APPROVE"),
            config
        )

        approval = final_result.get("approval_result", {})

        print("\n4. FINAL WORKFLOW RESULT")
        print("--------------------------------------")
        print("Order ID:", final_result.get("order_id"))
        print("Status:", approval.get("status"))
        print("Message:", final_result.get("final_message"))

        assert approval.get("success") is True
        assert approval.get("status") == "APPROVED"

        print("\n5. FINAL INVENTORY")
        print("--------------------------------------")

        products = database.get_products()

        for product in products:
            print(
                product["name"],
                "| Remaining stock:",
                product["stock_quantity"]
            )

        black_shirt = next(
            p for p in products if p["name"] == "Black Shirt"
        )

        assert black_shirt["stock_quantity"] == 10

        print("\nSUCCESS: AI approval workflow passed!")
        print("Original business.db was not modified.")
        print("Temporary database will be removed automatically.")


if __name__ == "__main__":
    main()
