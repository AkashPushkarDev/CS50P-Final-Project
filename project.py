import csv
import os
from datetime import date
from decimal import Decimal, InvalidOperation

DATA_FILE = "transactions.csv"
FIELDNAMES = ["customer", "date", "type", "amount", "note"]


def parse_amount(value):
    #Convert an input value to a positive Decimal rounded to 2 places.
    try:
        amount = Decimal(str(value).strip()).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        raise ValueError("Amount must be a valid number.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return amount


def load_transactions(filename=DATA_FILE):
    #Load transactions from a CSV file. Return an empty list if missing.
    if not os.path.exists(filename):
        return []

    transactions = []
    with open(filename, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != FIELDNAMES:
            raise ValueError("Invalid CSV header.")

        for row in reader:
            customer = row.get("customer", "").strip()
            kind = row.get("type", "").strip().lower()
            tx_date = row.get("date", "").strip()
            note = row.get("note", "").strip()

            if not customer or kind not in ("credit", "payment"):
                raise ValueError("Invalid customer or transaction type in CSV.")

            amount = parse_amount(row.get("amount", ""))
            date.fromisoformat(tx_date)

            transactions.append({
                "customer": customer,
                "date": tx_date,
                "type": kind,
                "amount": str(amount),
                "note": note,
            })
    return transactions


def save_transactions(transactions, filename=DATA_FILE):
    #Write all transactions to the CSV file.
    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        for tx in transactions:
            writer.writerow(tx)


def calculate_balance(transactions, customer):
    #Return a customer's current balance (total credits - total payments).
    target = customer.strip().lower()
    if not target:
        raise ValueError("Customer name cannot be empty.")

    balance = Decimal("0.00")
    for tx in transactions:
        if tx["customer"].strip().lower() == target:
            amount = parse_amount(tx["amount"])
            if tx["type"] == "credit":
                balance += amount
            else:
                balance -= amount
    return balance


def add_transaction(transactions, customer, kind, amount, note="", tx_date=None):
    #Validate and add a new credit or payment to the transactions list.
    customer = customer.strip()
    kind = kind.strip().lower()
    note = note.strip()

    if not customer:
        raise ValueError("Customer name cannot be empty.")
    if kind not in ("credit", "payment"):
        raise ValueError("Type must be 'credit' or 'payment'.")

    parsed_amount = parse_amount(amount)

    if kind == "payment":
        current_balance = calculate_balance(transactions, customer)
        if parsed_amount > current_balance:
            raise ValueError(f"Payment exceeds balance of Rs. {current_balance:.2f}.")

    if tx_date is None:
        tx_date = date.today().isoformat()
    else:
        date.fromisoformat(tx_date)

    tx = {
        "customer": customer,
        "date": tx_date,
        "type": kind,
        "amount": str(parsed_amount),
        "note": note,
    }
    transactions.append(tx)
    return tx


def get_top_debtors(transactions, limit=5):
    #Return a list of (customer, balance) tuples sorted highest to lowest.
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit must be a positive integer.")

    balances = {}
    for tx in transactions:
        name = tx["customer"].strip()
        key = name.lower()
        if key not in balances:
            balances[key] = {"name": name, "balance": Decimal("0.00")}

        amount = parse_amount(tx["amount"])
        if tx["type"] == "credit":
            balances[key]["balance"] += amount
        else:
            balances[key]["balance"] -= amount

    debtors = []
    for item in balances.values():
        if item["balance"] > 0:
            debtors.append((item["name"], item["balance"]))

    debtors.sort(key=lambda item: (-item[1], item[0].lower()))
    return debtors[:limit]


def print_customer_ledger(transactions, customer):
    #Print all transactions and the outstanding balance for one customer.
    target = customer.strip().lower()
    matches = []
    for tx in transactions:
        if tx["customer"].strip().lower() == target:
            matches.append(tx)

    if not matches:
        print("No transactions found for this customer.")
        return

    print(f"\nLedger for {customer.strip()}")
    print("-" * 55)
    for tx in matches:
        label = "Credit" if tx["type"] == "credit" else "Payment"
        print(f"{tx['date']} | {label:<7} | Rs. {Decimal(tx['amount']):>8.2f} | {tx['note']}")
    print("-" * 55)
    balance = calculate_balance(transactions, customer)
    print(f"Outstanding balance: Rs. {balance:.2f}")


def main():
    try:
        transactions = load_transactions()
    except (OSError, ValueError) as error:
        print(f"Error loading ledger: {error}")
        return

    print("=== UDHAAR KHATA ===")
    while True:
        print("\n1. Add credit")
        print("2. Record payment")
        print("3. View customer ledger")
        print("4. Show top debtors")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()

        if choice in ("1", "2"):
            customer = input("Customer name: ")
            amount = input("Amount (Rs.): ")
            note = input("Note (optional): ")
            kind = "credit" if choice == "1" else "payment"
            try:
                add_transaction(transactions, customer, kind, amount, note)
                save_transactions(transactions)
                print(f"{kind.title()} saved.")
            except (ValueError, OSError) as error:
                print(f"Error: {error}")

        elif choice == "3":
            customer = input("Customer name: ").strip()
            try:
                print_customer_ledger(transactions, customer)
            except ValueError as error:
                print(f"Error: {error}")

        elif choice == "4":
            debtors = get_top_debtors(transactions)
            if not debtors:
                print("No outstanding balances.")
            else:
                print("\nTop Debtors:")
                for rank, (name, balance) in enumerate(debtors, start=1):
                    print(f"{rank}. {name}: Rs. {balance:.2f}")

        elif choice == "5":
            print("Goodbye.")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
