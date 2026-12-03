"""
backend/main.py
CLI entry point for SpendWise — Personal Expense Intelligence System.
Run from the project root with: python -m backend.main
"""

from datetime import datetime
from backend.expenses import (
    add_expense,
    get_all_expenses,
    update_expense,
    delete_expense,
)
from backend.analytics import (
    summarize_month,
    calculate_budget_targets,
    compare_months,
)


def prompt_float(message):
    """Prompt until the user enters a valid positive number."""
    while True:
        try:
            value = float(input(message).strip())
            if value < 0:
                print("Please enter a non-negative amount.")
                continue
            return value
        except ValueError:
            print("Invalid number. Please try again.")


def prompt_int(message):
    """Prompt until the user enters a valid integer."""
    while True:
        try:
            return int(input(message).strip())
        except ValueError:
            print("Invalid integer. Please try again.")


def prompt_expense_type():
    """Prompt until the user enters 'essential' or 'discretionary'."""
    while True:
        value = input("Type (essential / discretionary): ").strip().lower()
        if value in ("essential", "discretionary"):
            return value
        print("Please type 'essential' or 'discretionary'.")


def prompt_date():
    """Prompt for a date in YYYY-MM-DD format (defaults to today if left blank)."""
    while True:
        raw = input("Date (YYYY-MM-DD, leave blank for today): ").strip()
        if not raw:
            return datetime.today().strftime("%Y-%m-%d")
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("Invalid date format. Use YYYY-MM-DD (e.g., 2026-12-03).")


def print_dict_report(title, data):
    """Display a dictionary returned by analytics.py in a readable format."""
    print(f"\n--- {title} ---")
    if not isinstance(data, dict):
        print(data)
        return
    for key, value in data.items():
        label = key.replace("_", " ").title()
        if isinstance(value, float):
            print(f"{label}: {value:,.2f}")
        else:
            print(f"{label}: {value}")


def handle_add_expense():
    print("\n--- Add New Expense ---")
    amount = prompt_float("Amount: ")
    category = input("Category (e.g., Food, Rent, Travel): ").strip()
    expense_type = prompt_expense_type()
    description = input("Description: ").strip()
    expense_date = prompt_date()

    new_id = add_expense(amount, category, expense_type, description, expense_date)
    print(f"Expense added successfully (ID: {new_id}).")


def handle_view_expenses():
    print("\n--- All Expenses ---")
    rows = get_all_expenses()
    if not rows:
        print("No expenses found.")
        return

    for row in rows:
        print(
            f"[{row['id']}] {row['expense_date']} | {row['category']} "
            f"({row['expense_type']}) | {float(row['amount']):,.2f} | {row['description']}"
        )


def handle_update_expense():
    print("\n--- Update Expense ---")
    expense_id = prompt_int("Enter Expense ID to update: ")
    amount = prompt_float("New Amount: ")
    category = input("New Category: ").strip()
    expense_type = prompt_expense_type()
    description = input("New Description: ").strip()
    expense_date = prompt_date()

    updated = update_expense(
        expense_id, amount, category, expense_type, description, expense_date
    )
    if updated:
        print(f"Expense {expense_id} updated.")
    else:
        print(f"No expense found with ID {expense_id}.")


def handle_delete_expense():
    print("\n--- Delete Expense ---")
    expense_id = prompt_int("Enter Expense ID to delete: ")
    deleted = delete_expense(expense_id)
    if deleted:
        print(f"Expense {expense_id} deleted.")
    else:
        print(f"No expense found with ID {expense_id}.")


def handle_monthly_summary():
    print("\n--- Monthly Summary ---")
    year = prompt_int("Year (e.g., 2026): ")
    month = prompt_int("Month (1-12): ")
    summary = summarize_month(year, month)
    print_dict_report(f"Summary for {year}-{month:02d}", summary)


def handle_budget_check():
    print("\n--- Budget & Savings Check (5% Buffer / 15% Savings) ---")
    income = prompt_float("Monthly Income: ")
    year = prompt_int("Year (e.g., 2026): ")
    month = prompt_int("Month (1-12): ")
    report = calculate_budget_targets(income, year, month)
    print_dict_report(f"Budget Targets for {year}-{month:02d}", report)


def handle_compare_months():
    print("\n--- Compare Two Months ---")
    year1 = prompt_int("First Year: ")
    month1 = prompt_int("First Month (1-12): ")
    year2 = prompt_int("Second Year: ")
    month2 = prompt_int("Second Month (1-12): ")
    comparison = compare_months(year1, month1, year2, month2)
    print_dict_report(
        f"Comparison: {year1}-{month1:02d} vs {year2}-{month2:02d}", comparison
    )


def main():
    while True:
        print("\n=== SpendWise CLI ===")
        print("1. Add expense")
        print("2. View all expenses")
        print("3. Update expense")
        print("4. Delete expense")
        print("5. Monthly summary (Essential vs. Discretionary)")
        print("6. Budget & savings check (5% buffer / 15% savings)")
        print("7. Compare two months")
        print("8. Exit")

        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            handle_add_expense()
        elif choice == "2":
            handle_view_expenses()
        elif choice == "3":
            handle_update_expense()
        elif choice == "4":
            handle_delete_expense()
        elif choice == "5":
            handle_monthly_summary()
        elif choice == "6":
            handle_budget_check()
        elif choice == "7":
            handle_compare_months()
        elif choice == "8":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()