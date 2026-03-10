"""General Ledger report – detailed listing grouped by account."""

from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.models.accounting import Account, JournalEntry, LedgerLine


def generate_general_ledger_report(
    db: Session,
    client_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> dict:
    """Full general ledger grouped by account with running balances."""
    if end_date is None:
        end_date = date.today()
    if start_date is None:
        start_date = date(end_date.year, 1, 1)

    accounts = (
        db.query(Account)
        .filter(Account.client_id == client_id, Account.is_active == True)
        .order_by(Account.code)
        .all()
    )

    ledger: list[dict] = []

    for acct in accounts:
        lines = (
            db.query(LedgerLine, JournalEntry)
            .join(JournalEntry, LedgerLine.journal_entry_id == JournalEntry.id)
            .filter(LedgerLine.account_id == acct.id)
            .filter(JournalEntry.date >= start_date)
            .filter(JournalEntry.date <= end_date)
            .order_by(JournalEntry.date, JournalEntry.id)
            .all()
        )

        if not lines:
            continue

        running = 0.0
        entries = []
        for ll, je in lines:
            running += ll.debit - ll.credit
            entries.append({
                "date": je.date.isoformat(),
                "journal_entry_id": je.id,
                "memo": je.memo,
                "debit": ll.debit,
                "credit": ll.credit,
                "running_balance": round(running, 2),
                "description": ll.description,
            })

        ledger.append({
            "account_code": acct.code,
            "account_name": acct.name,
            "account_type": acct.account_type,
            "entries": entries,
            "total_debits": round(sum(e["debit"] for e in entries), 2),
            "total_credits": round(sum(e["credit"] for e in entries), 2),
            "ending_balance": entries[-1]["running_balance"] if entries else 0,
        })

    return {
        "title": "General Ledger",
        "period_start": start_date.isoformat(),
        "period_end": end_date.isoformat(),
        "accounts": ledger,
    }
