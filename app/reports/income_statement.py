"""Income Statement (Profit & Loss) report generator."""

from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.models.accounting import Account, JournalEntry, LedgerLine


def generate_income_statement(
    db: Session,
    client_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> dict:
    """
    Generate an income statement for a given period.

    Revenue - Expenses = Net Income
    """
    if end_date is None:
        end_date = date.today()
    if start_date is None:
        start_date = date(end_date.year, 1, 1)

    accounts = db.query(Account).filter(Account.client_id == client_id).all()
    acct_map = {a.id: a for a in accounts}

    query = (
        db.query(
            LedgerLine.account_id,
            LedgerLine.debit,
            LedgerLine.credit,
        )
        .join(JournalEntry, LedgerLine.journal_entry_id == JournalEntry.id)
        .filter(JournalEntry.client_id == client_id)
        .filter(JournalEntry.date >= start_date)
        .filter(JournalEntry.date <= end_date)
    )

    balances: dict[int, float] = {}
    for acct_id, debit, credit in query.all():
        balances[acct_id] = balances.get(acct_id, 0) + debit - credit

    revenue_items = []
    expense_items = []

    for acct_id, balance in balances.items():
        acct = acct_map.get(acct_id)
        if not acct:
            continue

        if acct.account_type == "revenue":
            # Revenue accounts have credit-normal balance → negate
            revenue_items.append({
                "code": acct.code,
                "name": acct.name,
                "amount": round(-balance, 2),
            })
        elif acct.account_type == "expense":
            expense_items.append({
                "code": acct.code,
                "name": acct.name,
                "amount": round(balance, 2),
            })

    total_revenue = round(sum(r["amount"] for r in revenue_items), 2)
    total_expenses = round(sum(e["amount"] for e in expense_items), 2)
    net_income = round(total_revenue - total_expenses, 2)

    return {
        "title": "Income Statement",
        "period_start": start_date.isoformat(),
        "period_end": end_date.isoformat(),
        "revenue": sorted(revenue_items, key=lambda x: x["code"]),
        "expenses": sorted(expense_items, key=lambda x: x["code"]),
        "total_revenue": total_revenue,
        "total_expenses": total_expenses,
        "net_income": net_income,
    }
