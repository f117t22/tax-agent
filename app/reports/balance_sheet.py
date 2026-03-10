"""Balance Sheet report generator."""

from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.models.accounting import Account, JournalEntry, LedgerLine


def generate_balance_sheet(
    db: Session,
    client_id: int,
    as_of_date: Optional[date] = None,
) -> dict:
    """
    Generate a balance sheet as of a given date.

    Assets = Liabilities + Equity
    """
    if as_of_date is None:
        as_of_date = date.today()

    accounts = db.query(Account).filter(Account.client_id == client_id).all()
    acct_map = {a.id: a for a in accounts}

    # Sum up debits and credits per account up to as_of_date
    query = (
        db.query(
            LedgerLine.account_id,
            LedgerLine.debit,
            LedgerLine.credit,
        )
        .join(JournalEntry, LedgerLine.journal_entry_id == JournalEntry.id)
        .filter(JournalEntry.client_id == client_id)
        .filter(JournalEntry.date <= as_of_date)
    )

    balances: dict[int, float] = {}
    for acct_id, debit, credit in query.all():
        balances[acct_id] = balances.get(acct_id, 0) + debit - credit

    # Organize by type
    assets = []
    liabilities = []
    equity = []

    # Revenue and expenses roll into retained earnings for the balance sheet
    retained_earnings_adjustment = 0.0

    for acct_id, balance in balances.items():
        acct = acct_map.get(acct_id)
        if not acct:
            continue

        entry = {
            "code": acct.code,
            "name": acct.name,
            "balance": round(balance, 2),
        }

        if acct.account_type == "asset":
            assets.append(entry)
        elif acct.account_type == "liability":
            # Liabilities have credit-normal balance
            entry["balance"] = round(-balance, 2)
            liabilities.append(entry)
        elif acct.account_type == "equity":
            entry["balance"] = round(-balance, 2)
            equity.append(entry)
        elif acct.account_type == "revenue":
            # Revenue (credit-normal) rolls to retained earnings
            retained_earnings_adjustment += -balance
        elif acct.account_type == "expense":
            # Expenses (debit-normal) reduce retained earnings
            retained_earnings_adjustment -= balance

    # Add net income to equity as retained earnings
    equity.append({
        "code": "NET",
        "name": "Net Income (Current Period)",
        "balance": round(retained_earnings_adjustment, 2),
    })

    total_assets = round(sum(a["balance"] for a in assets), 2)
    total_liabilities = round(sum(l["balance"] for l in liabilities), 2)
    total_equity = round(sum(e["balance"] for e in equity), 2)

    return {
        "title": "Balance Sheet",
        "as_of_date": as_of_date.isoformat(),
        "assets": sorted(assets, key=lambda x: x["code"]),
        "liabilities": sorted(liabilities, key=lambda x: x["code"]),
        "equity": sorted(equity, key=lambda x: x["code"]),
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "total_equity": total_equity,
        "total_liabilities_and_equity": round(total_liabilities + total_equity, 2),
        "is_balanced": total_assets == round(total_liabilities + total_equity, 2),
    }
