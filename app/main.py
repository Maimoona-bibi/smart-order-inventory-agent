
from pathlib import Path
import sys
from uuid import uuid4

import streamlit as st
from langgraph.types import Command


# Make the main project folder accessible
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from graph.workflow import workflow
from database.db import get_products, get_connection

def get_recent_orders(limit=10):
    """Retrieve the latest orders from the database."""

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT
                o.order_id,
                o.customer_name,
                p.name AS product_name,
                oi.quantity,
                o.total_amount_pkr,
                o.status,
                o.created_at
            FROM orders o
            JOIN order_items oi
                ON o.order_id = oi.order_id
            JOIN products p
                ON oi.product_id = p.product_id
            ORDER BY o.order_id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
# -------------------------------------
# Page Configuration
# -------------------------------------

st.set_page_config(
    page_title="Smart Order & Inventory Agent",
    page_icon="📦",
    layout="wide"
)


# -------------------------------------
# Session State
# -------------------------------------

if "workflow_status" not in st.session_state:
    st.session_state.workflow_status = "idle"

if "workflow_result" not in st.session_state:
    st.session_state.workflow_result = None

if "thread_config" not in st.session_state:
    st.session_state.thread_config = None


# -------------------------------------
# Application Heading
# -------------------------------------

st.title("📦 Smart Order & Inventory Agent")

st.markdown(
    """
    An Agentic AI system that helps small businesses
    understand customer orders, check inventory,
    generate invoices, verify orders and manage
    owner approvals.
    """
)

st.divider()


# -------------------------------------
# Sidebar: Inventory
# -------------------------------------

with st.sidebar:
    st.header("📋 Current Inventory")

    try:
        products = get_products()

        for product in products:
            st.metric(
                label=product["name"],
                value=f'{product["stock_quantity"]} units',
                help=f'Price: Rs. {product["unit_price_pkr"]:,}'
            )

    except Exception as error:
        st.error(f"Unable to load inventory: {error}")

# -------------------------------------
# Recent Order History
# -------------------------------------

with st.expander("📜 View Recent Orders", expanded=False):

    st.subheader("Recent Orders")

    try:
        recent_orders = get_recent_orders(10)

        if recent_orders:
            st.dataframe(
                recent_orders,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No orders available yet.")

    except Exception as error:
        st.error(f"Unable to load order history: {error}")
        
# -------------------------------------
# Customer Order Input
# -------------------------------------

st.subheader("Create a New Order")

st.write(
    "Enter the customer's request in normal English. "
    "The AI agent will extract the order details."
)

with st.form("customer_order_form"):

    request_text = st.text_area(
        "Customer Request",
        placeholder="Example: Ali wants to order 2 Black Shirts.",
        height=110
    )

    process_order = st.form_submit_button(
        "Process Order",
        type="primary",
        use_container_width=True
    )


# -------------------------------------
# Start LangGraph Workflow
# -------------------------------------

if process_order:

    if not request_text.strip():

        st.warning("Please enter a customer order request.")

    else:

        config = {
            "configurable": {
                "thread_id": str(uuid4())
            }
        }

        try:
            with st.spinner(
                "AI is understanding and processing the order..."
            ):

                result = workflow.invoke(
                    {
                        "request_text": request_text.strip(),
                        "error": ""
                    },
                    config
                )

            st.session_state.thread_config = config
            st.session_state.workflow_result = result

            if "__interrupt__" in result:
                st.session_state.workflow_status = "awaiting_approval"
            else:
                st.session_state.workflow_status = "finished"

            st.rerun()

        except Exception as error:
            st.error(f"Workflow failed: {error}")


# -------------------------------------
# Show Order Processing Result
# -------------------------------------

result = st.session_state.workflow_result

if result is not None:

    st.divider()

    st.subheader("Order Processing Results")

    if result.get("error"):

        st.error(result["error"])

        if result.get("final_message"):
            st.info(result["final_message"])

    elif st.session_state.workflow_status in [
        "awaiting_approval",
        "finished"
    ]:

        # Extracted customer details
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Customer",
                result.get("customer_name", "Not available")
            )

        with col2:
            st.metric(
                "Product",
                result.get("product_name", "Not available")
            )

        with col3:
            st.metric(
                "Quantity",
                result.get("quantity", 0)
            )

        # Invoice information
        invoice = result.get("invoice_result", {})

        if invoice.get("success"):

            st.subheader("Invoice Details")

            col1, col2 = st.columns(2)

            with col1:
                st.write("Unit Price")
                st.write(
                    f'Rs. {invoice["unit_price_pkr"]:,}'
                )

            with col2:
                st.write("Total Amount")
                st.write(
                    f'Rs. {invoice["total_amount_pkr"]:,}'
                )

        # Verification details
        verification = result.get(
            "verification_result", {}
        )

        if verification:

            st.subheader("Verification Results")

            if verification.get("success"):

                st.success("All verification checks passed.")

            else:

                st.error("Order verification failed.")

            for check_name, passed in verification.get(
                "checks", {}
            ).items():

                if passed:
                    st.write(f"✅ {check_name.replace('_', ' ').title()}")
                else:
                    st.write(f"❌ {check_name.replace('_', ' ').title()}")

        # ---------------------------------
        # Owner Approval Section
        # ---------------------------------

        if st.session_state.workflow_status == "awaiting_approval":

            st.divider()

            st.subheader("Owner Approval Required")

            st.warning(
                "Please review the order before approving it. "
                "Inventory will only change after approval."
            )

            approve_col, reject_col = st.columns(2)

            with approve_col:

                approve_clicked = st.button(
                    "✅ Approve Order",
                    use_container_width=True,
                    type="primary"
                )

            with reject_col:

                reject_clicked = st.button(
                    "❌ Reject Order",
                    use_container_width=True
                )

            if approve_clicked or reject_clicked:

                decision = (
                    "APPROVE"
                    if approve_clicked
                    else "REJECT"
                )

                try:

                    with st.spinner("Updating order status..."):

                        final_result = workflow.invoke(
                            Command(resume=decision),
                            st.session_state.thread_config
                        )

                    st.session_state.workflow_result = final_result
                    st.session_state.workflow_status = "finished"

                    st.rerun()

                except Exception as error:

                    st.error(
                        f"Unable to complete approval: {error}"
                    )

        # ---------------------------------
        # Final Result
        # ---------------------------------

        elif st.session_state.workflow_status == "finished":

            approval = result.get("approval_result", {})

            st.divider()
            st.subheader("Final Order Status")

            if approval.get("success"):

                if approval.get("status") == "APPROVED":

                    st.success(
                        "Order approved successfully! "
                        "Inventory has been updated."
                    )

                elif approval.get("status") == "REJECTED":

                    st.info(
                        "Order rejected. Inventory remains unchanged."
                    )

            elif result.get("final_message"):

                st.info(result["final_message"])

            if approval.get("order_id"):

                st.write(
                    f'Order ID: {approval["order_id"]}'
                )

            # Refresh inventory after decision
            st.subheader("Updated Inventory")

            for product in get_products():

                st.write(
                    f'{product["name"]}: '
                    f'{product["stock_quantity"]} units'
                )


# -------------------------------------
# Footer
# -------------------------------------

st.divider()

st.caption(
    "Smart Order & Inventory Agent | "
    "Powered by Python, LangGraph, Groq and SQLite"
)
