
import pytest

from tools.inventory_tools import check_stock


def test_check_stock_success(test_database):
    result = check_stock("Black Shirt", 2)

    assert result["success"] is True
    assert result["product_name"] == "Black Shirt"
    assert result["available_stock"] == 12
    assert result["is_available"] is True


def test_check_stock_case_insensitive(test_database):
    result = check_stock("black shirt", 1)

    assert result["success"] is True
    assert result["product_name"] == "Black Shirt"


def test_check_stock_insufficient_quantity(test_database):
    result = check_stock("Black Shirt", 13)

    assert result["success"] is True
    assert result["is_available"] is False


def test_check_stock_unknown_product(test_database):
    result = check_stock("Unknown Product", 1)

    assert result["success"] is False


def test_check_stock_empty_product_name(test_database):
    result = check_stock(" ", 1)

    assert result["success"] is False


@pytest.mark.parametrize(
    "quantity",
    [0, -1, 1.5, True, "2", None]
)
def test_check_stock_invalid_quantity(test_database, quantity):
    result = check_stock("Black Shirt", quantity)

    assert result["success"] is False
