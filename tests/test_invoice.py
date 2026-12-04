
from tools.invoice_tools import calculate_invoice
from tools.inventory_tools import check_stock


def test_invoice_calculation_success(test_database):
    result = calculate_invoice("Black Shirt", 2)

    assert result["success"] is True
    assert result["unit_price_pkr"] == 1500
    assert result["total_amount_pkr"] == 3000


def test_invoice_insufficient_stock(test_database):
    result = calculate_invoice("Black Shirt", 13)

    assert result["success"] is False
    assert "insufficient stock" in result["message"].lower()


def test_invoice_unknown_product(test_database):
    result = calculate_invoice("Unknown Product", 1)

    assert result["success"] is False


def test_invoice_does_not_change_stock(test_database):
    calculate_invoice("Black Shirt", 2)

    stock = check_stock("Black Shirt", 1)

    assert stock["available_stock"] == 12
