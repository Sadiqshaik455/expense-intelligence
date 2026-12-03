"""
backend/analytics.py
SpendWise intelligence logic: Essential vs. Discretionary breakdown,
5% buffer & 15% savings budget checks, and month-over-month comparisons.
"""

from backend.expenses import get_expenses_by_month


def summarize_month(year, month):
    """Calculate Essential vs. Discretionary totals and percentage split for a month."""
    rows = get_expenses_by_month(year, month)

    essential_total = 0.0
    discretionary_total = 0.0

    for row in rows:
        amount = float(row["amount"])
        expense_type = (row.get("expense_type") or "").strip().lower()
        if expense_type == "essential":
            essential_total += amount
        else:
            discretionary_total += amount

    total_spent = essential_total + discretionary_total

    if total_spent > 0:
        essential_pct = round((essential_total / total_spent) * 100, 2)
        discretionary_pct = round((discretionary_total / total_spent) * 100, 2)
    else:
        essential_pct = 0.0
        discretionary_pct = 0.0

    return {
        "total_spent": round(total_spent, 2),
        "essential_total": round(essential_total, 2),
        "discretionary_total": round(discretionary_total, 2),
        "essential_percent": essential_pct,
        "discretionary_percent": discretionary_pct,
        "transaction_count": len(rows),
    }


def calculate_budget_targets(monthly_income, year, month):
    """
    Set aside 5% buffer and 15% savings from monthly income,
    then check if actual spending stayed within the remaining 80% budget.
    """
    summary = summarize_month(year, month)
    total_spent = summary["total_spent"]

    buffer_amount = round(monthly_income * 0.05, 2)
    savings_target = round(monthly_income * 0.15, 2)
    spendable_budget = round(monthly_income * 0.80, 2)
    remaining_budget = round(spendable_budget - total_spent, 2)

    return {
        "monthly_income": round(float(monthly_income), 2),
        "buffer_5_percent": buffer_amount,
        "savings_15_percent": savings_target,
        "spendable_budget_80_percent": spendable_budget,
        "actual_spent": total_spent,
        "remaining_budget": remaining_budget,
        "within_budget": total_spent <= spendable_budget,
    }


def compare_months(year1, month1, year2, month2):
    """Compare total spending between two months and compute the change."""
    first = summarize_month(year1, month1)
    second = summarize_month(year2, month2)

    total1 = first["total_spent"]
    total2 = second["total_spent"]
    difference = round(total2 - total1, 2)

    if total1 > 0:
        percent_change = round((difference / total1) * 100, 2)
    else:
        percent_change = 0.0

    return {
        f"{year1}-{month1:02d}_total": total1,
        f"{year2}-{month2:02d}_total": total2,
        "difference": difference,
        "percent_change": percent_change,
    }