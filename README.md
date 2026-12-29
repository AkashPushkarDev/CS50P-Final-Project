# Udhaar Khata
#### Video Demo: https://youtu.be/BgDtZwZfdaM
#### Description:

Udhaar Khata is a command-line credit ledger designed for a small neighbourhood shop. In many local shops, customer purchases made on credit (known as *udhaar*) are still tracked in paper notebooks or from memory. Over time, entries can be missed, totals can be added incorrectly, and it becomes difficult to quickly see who still owes money. Udhaar Khata solves this problem with a simple, offline Python application that records credits, logs repayments, calculates accurate balances, and lists the customers with the highest unpaid amounts. Everything is stored locally in a CSV file, so the shopkeeper does not need an internet connection, account, database server, or paid software.

## Features

- **Add credit:** Record a purchase made on credit for a customer, increasing their outstanding balance.
- **Record payment:** Record a repayment from a customer, decreasing their outstanding balance. Payments cannot exceed what the customer currently owes.
- **Input validation:** Reject empty customer names, invalid transaction types, non-positive or non-numeric amounts, and invalid dates.
- **Customer ledger:** View every credit and payment for a specific customer along with their current outstanding balance.
- **Top debtors report:** Display customers with positive unpaid balances sorted from highest to lowest.
- **CSV persistence:** Automatically save and load all transactions in `transactions.csv`, which can also be opened in spreadsheet software like Excel or Google Sheets.

## Design Choices

- **Exact currency math with `Decimal`:** Instead of using standard floating-point numbers (`float`), which can introduce small binary rounding errors (such as `0.1 + 0.2`), all monetary values are parsed and calculated using Python's `decimal.Decimal` rounded to two decimal places.
- **Case-insensitive customer matching:** Customer names are normalized with `.lower()` during lookups so that entries like `Asha` and `asha` refer to the same customer ledger, while preserving the customer's original display name.
- **Simple local storage:** Storing data in a plain CSV file with Python's built-in `csv` module keeps the project lightweight, readable, and easy to back up without requiring an external database.

## Project Files

- **`project.py`:** Contains the complete command-line application and all core logic:
  - `parse_amount(value)`: Converts user or CSV input into a positive `Decimal` rounded to two decimal places, raising a `ValueError` for invalid or non-positive values.
  - `load_transactions(filename)`: Reads existing ledger entries from `transactions.csv` using `csv.DictReader` and returns an empty list if the file does not yet exist.
  - `save_transactions(transactions, filename)`: Writes the current list of transactions back to `transactions.csv` using `csv.DictWriter`.
  - `calculate_balance(transactions, customer)`: Computes a customer's net outstanding balance (`total credits - total payments`).
  - `add_transaction(transactions, customer, kind, amount, note, tx_date)`: Validates inputs, checks that payments do not exceed the current balance, assigns today's ISO date when omitted, and appends the transaction.
  - `get_top_debtors(transactions, limit)`: Aggregates balances across all customers, filters to positive balances, and returns the highest debtors first.
  - `print_customer_ledger(transactions, customer)`: Prints a formatted history of one customer's credits and payments along with their remaining balance.
  - `main()`: Loads the ledger, runs the interactive 5-option terminal menu, handles user input errors gracefully, and saves changes after each valid transaction.
- **`test_project.py`:** Contains automated `pytest` unit tests for the project's custom functions: `test_parse_amount`, `test_add_transaction`, `test_calculate_balance`, `test_get_top_debtors`, and `test_save_and_load_transactions` (which uses pytest's `tmp_path` fixture so real ledger data is never modified).
- **`requirements.txt`:** Lists the testing dependency (`pytest>=8.0`). The application itself relies solely on Python's standard library (`csv`, `os`, `datetime`, and `decimal`).

## How to Run

1. Open a terminal in the `project` directory.
2. Install the testing dependency:

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
python project.py
```

4. Run the test suite:

```bash
pytest -q
```

The program creates `transactions.csv` in the project directory after the first successful credit or payment is saved.

## CSV Format

Each row in `transactions.csv` uses the following columns:

| Column | Description |
| --- | --- |
| `customer` | Customer name |
| `date` | Transaction date in `YYYY-MM-DD` format |
| `type` | `credit` or `payment` |
| `amount` | Positive rupee amount (`0.00` format) |
| `note` | Optional description of the item or payment |

**Outstanding balance = total credits − total payments**

## Limitations and Future Improvements

Udhaar Khata is built as a learning project for a single shopkeeper using one local CSV file at a time. It does not currently support multi-user access, user authentication, encryption, automatic backups, or editing/deleting past entries. Future improvements could include unique customer IDs, transaction reversal/editing, date-range summary reports, and exporting receipts.