
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from langgraph.types import Command

import database.db as database


def main():
    # Use a temporary database instead of the original business.db
    with TemporaryDirectory(prefix="smart_order_llm_") as temp_dir:

        temp_path = Path(temp_dir)

        database.DATA_DIR = temp_path
        database.DB_PATH = temp_path / "business_test.db"

        # Initialize temporary inventory
        database.init_db()
        database.seed_products()

        # Import workflow after setting up the temporary database
        from graph.workflow import workflow

        config = {
            "configurable": {
                "thread_id": f"natural-language-{uuid4()}"
            }
        }

        # Only natural-language request is provided.
        # Gemini/Groq extracted fields are NOT supplied manually.
        initial_state = {
            "request_text": "Ali wants to order 2 Black Shirts.",
            "error": ""
        }

        print("\n======================================")
        print(" NATURAL LANGUAGE WORKFLOW TEST")
        print("======================================")

        # Start complete LangGraph workflow
        result = workflow.invoke(initial_state, config)

        if "__interrupt__" not in result:
            print("\nWorkflow failed to reach owner approval.")
            print(result)
            return

        print("\n1. AI EXTRACTED ORDER DETAILS")
        print("--------------------------------------")
        print("Customer:", result["customer_name"])
        print("Product:", result["product_name"])
        print("Quantity:", result["quantity"])

        print("\n2. INVOICE DETAILS")
        print("--------------------------------------")
        print("Total Amount:", result["invoice_result"]["total_amount_pkr"])

        print("\n3. VERIFICATION RESULT")
        print("--------------------------------------")
        print(result["verification_result"])

        if not result["verification_result"]["success"]:
            print("\nVerification failed. Order will not be approved.")
            return

        print("\n4. OWNER DECISION: REJECT")
        print("--------------------------------------")

        # Reject the order to avoid stock deduction
        final_result = workflow.invoke(
            Command(resume="REJECT"),
            config
        )

        print("\n5. FINAL WORKFLOW RESULT")
        print("--------------------------------------")
        print("Order ID:", final_result.get("order_id"))
        print("Final Status:", final_result.get("approval_result", {}).get("status"))
        print("Final Message:", final_result.get("final_message"))

        # Verify that rejection did not change inventory
        print("\n6. FINAL INVENTORY")
        print("--------------------------------------")

        for product in database.get_products():
            print(
                product["name"],
                "| Remaining stock:",
                product["stock_quantity"]
            )

        print("\nOriginal business.db was not modified.")
        print("Temporary test database will be removed automatically.")


if __name__ == "__main__":
    main()
