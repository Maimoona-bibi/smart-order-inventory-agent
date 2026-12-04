
from tools.order_tools import (
    create_order,
    approve_order,
    reject_order
)

from tools.inventory_tools import check_stock


def test_create_order_success(test_database):
    result = create_order("Ali", "Black Shirt", 2)

    assert result["success"] is True
    assert result["status"] == "PENDING"
    assert result["total_amount_pkr"] == 3000

    stock = check_stock("Black Shirt", 1)
    assert stock["available_stock"] == 12


def test_create_order_empty_customer(test_database):
    result = create_order(" ", "Black Shirt", 1)

    assert result["success"] is False


def test_create_order_insufficient_stock(test_database):
    result = create_order("Ali", "Black Shirt", 13)

    assert result["success"] is False


def test_approve_order_updates_stock_once(test_database):
    order = create_order("Ali", "Black Shirt", 2)

    result = approve_order(order["order_id"])

    assert result["success"] is True
    assert result["status"] == "APPROVED"

    stock = check_stock("Black Shirt", 1)
    assert stock["available_stock"] == 10

    # Duplicate approval should fail
    duplicate = approve_order(order["order_id"])

    assert duplicate["success"] is False

    stock = check_stock("Black Shirt", 1)
    assert stock["available_stock"] == 10


def test_reject_order_preserves_inventory(test_database):
    order = create_order("Sara", "Black Shirt", 2)

    result = reject_order(order["order_id"])

    assert result["success"] is True
    assert result["status"] == "REJECTED"

    stock = check_stock("Black Shirt", 1)
    assert stock["available_stock"] == 12

    # Duplicate rejection should fail
    duplicate = reject_order(order["order_id"])

    assert duplicate["success"] is False


def test_approve_unknown_order(test_database):
    result = approve_order(9999)

    assert result["success"] is False


def test_reject_unknown_order(test_database):
    result = reject_order(9999)

    assert result["success"] is False
