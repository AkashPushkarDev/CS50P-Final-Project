from decimal import Decimal
import pytest

from project import (
    add_transaction,
    calculate_balance,
    get_top_debtors,
    load_transactions,
    parse_amount,
    save_transactions,
)


def test_parse_amount():
    assert parse_amount("100") == Decimal("100.00")
    assert parse_amount("49.5") == Decimal("49.50")
    with pytest.raises(ValueError):
        parse_amount("-10")
    with pytest.raises(ValueError):
        parse_amount("0")
    with pytest.raises(ValueError):
        parse_amount("abc")


def test_add_transaction():
    transactions = []
    tx = add_transaction(transactions, "Asha", "credit", "250.50", "Groceries", "2026-12-01")
    assert len(transactions) == 1
    assert tx["customer"] == "Asha"
    assert tx["amount"] == "250.50"

    with pytest.raises(ValueError):
        add_transaction(transactions, "", "credit", "100")
    with pytest.raises(ValueError):
        add_transaction(transactions, "Asha", "refund", "10")
    with pytest.raises(ValueError):
        add_transaction(transactions, "Asha", "payment", "500")


def test_calculate_balance():
    transactions = []
    add_transaction(transactions, "Asha", "credit", "250.50", "Groceries", "2026-12-01")
    add_transaction(transactions, "Asha", "payment", "100", "Cash", "2026-12-02")
    assert calculate_balance(transactions, "asha") == Decimal("150.50")

    with pytest.raises(ValueError):
        calculate_balance(transactions, "   ")


def test_get_top_debtors():
    transactions = []
    add_transaction(transactions, "Asha", "credit", "200")
    add_transaction(transactions, "Ravi", "credit", "500")
    add_transaction(transactions, "Neha", "credit", "300")
    add_transaction(transactions, "Ravi", "payment", "100")

    assert get_top_debtors(transactions, 2) == [
        ("Ravi", Decimal("400.00")),
        ("Neha", Decimal("300.00")),
    ]
    with pytest.raises(ValueError):
        get_top_debtors(transactions, 0)


def test_save_and_load_transactions(tmp_path):
    transactions = []
    add_transaction(transactions, "Asha", "credit", "99.99", "Notebook", "2026-12-01")
    file_path = tmp_path / "test_ledger.csv"

    save_transactions(transactions, file_path)
    loaded = load_transactions(file_path)
    assert loaded == transactions