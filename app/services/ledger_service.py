"""General Ledger and Chart of Accounts service."""

from datetime import date
from typing import Optional

from sqlalchemy.orm import Session

from app.models.accounting import Account, JournalEntry, LedgerLine


# ── Default Chart of Accounts ────────────────────────────────────────
DEFAULT_COA = [
    # Assets
    ("1000", "Cash and Bank Accounts", "asset", "current_asset"),
    ("1100", "Accounts Receivable", "asset", "current_asset"),
    ("1200", "Inventory", "asset", "current_asset"),
    ("1500", "Fixed Assets", "asset", "fixed_asset"),
    # Liabilities
    ("2000", "Accounts Payable", "liability", "current_liability"),
    ("2100", "Credit Card Payable", "liability", "current_liability"),
    ("2200", "Sales Tax Payable", "liability", "current_liability"),
    ("2300", "Payroll Tax Payable", "liability", "current_liability"),
    ("2500", "Loans Payable", "liability", "long_term_liability"),
    # Equity
    ("3000", "Owner's Equity", "equity", None),
    ("3100", "Retained Earnings", "equity", None),
    # Revenue
    ("4000", "Sales Revenue", "revenue", None),
    ("4100", "Service Revenue", "revenue", None),
    ("4200", "Third-Party Platform Revenue", "revenue", None),
    # Expenses
    ("5000", "Cost of Goods Sold", "expense", None),
    ("6000", "Payroll Expense", "expense", None),
    ("6100", "Payroll Tax Expense", "expense", None),
    ("6200", "Rent Expense", "expense", None),
    ("6300", "Utilities Expense", "expense", None),
    ("6400", "Office Supplies", "expense", None),
    ("6500", "Platform Fees", "expense", None),
    ("6600", "Credit Card Expense", "expense", None),
    ("6900", "Miscellaneous Expense", "expense", None),
]


def seed_default_accounts(db: Session, client_id: int) -> list[Account]:
    """Create a standard chart of accounts for a new client."""
    existing = db.query(Account).filter(Account.client_id == client_id).count()
    if existing > 0:
        return list(db.query(Account).filter(Account.client_id == client_id).all())

    accounts = []
    for code, name, atype, sub in DEFAULT_COA:
        acct = Account(
            client_id=client_id,
            code=code,
            name=name,
            account_type=atype,
            sub_type=sub,
        )
        db.add(acct)
        accounts.append(acct)
    db.commit()
    for a in accounts:
        db.refresh(a)
    return accounts


def get_account_by_code(db: Session, client_id: int, code: str) -> Optional[Account]:
    return db.query(Account).filter(
        Account.client_id == client_id, Account.code == code
    ).first()


# ── Category → account mapping (used by auto-posting) ───────────────
CATEGORY_ACCOUNT_MAP = {
    # category → (debit_code, credit_code)
    "bank_deposit": ("1000", "4000"),
    "bank_withdrawal": ("6900", "1000"),
    "credit_card_expense": ("6600", "2100"),
    "payroll_expense": ("6000", "1000"),
    "payroll_tax": ("6100", "2300"),
    "sales_tax_liability": ("1000", "2200"),
    "sales_revenue": ("1000", "4000"),
    "1099k_revenue": ("1000", "4200"),
    "1099k_fees": ("6500", "1000"),
}


def create_journal_entry(
    db: Session,
    client_id: int,
    txn_date: date,
    memo: str,
    lines: list[dict],
    source_document_id: Optional[int] = None,
) -> JournalEntry:
    """
    Create a balanced journal entry.

    `lines` is a list of dicts: {"account_id": int, "debit": float, "credit": float, "description": str}
    """
    total_debits = sum(l.get("debit", 0) for l in lines)
    total_credits = sum(l.get("credit", 0) for l in lines)
    if round(total_debits, 2) != round(total_credits, 2):
        raise ValueError(
            f"Journal entry out of balance: debits={total_debits:.2f} credits={total_credits:.2f}"
        )

    entry = JournalEntry(
        client_id=client_id,
        date=txn_date,
        memo=memo,
        source_document_id=source_document_id,
    )
    db.add(entry)
    db.flush()

    for l in lines:
        line = LedgerLine(
            journal_entry_id=entry.id,
            account_id=l["account_id"],
            debit=l.get("debit", 0),
            credit=l.get("credit", 0),
            description=l.get("description", ""),
        )
        db.add(line)

    db.commit()
    db.refresh(entry)
    return entry


def auto_post_transactions(
    db: Session,
    client_id: int,
    parsed_transactions: list,
    source_document_id: Optional[int] = None,
) -> list[JournalEntry]:
    """Map parsed transactions to journal entries using category→account mapping."""
    entries = []
    for txn in parsed_transactions:
        category = txn.category or ("bank_deposit" if txn.amount >= 0 else "bank_withdrawal")
        mapping = CATEGORY_ACCOUNT_MAP.get(category)
        if not mapping:
            continue

        debit_code, credit_code = mapping
        debit_acct = get_account_by_code(db, client_id, debit_code)
        credit_acct = get_account_by_code(db, client_id, credit_code)
        if not debit_acct or not credit_acct:
            continue

        amount = abs(txn.amount)
        je = create_journal_entry(
            db,
            client_id,
            txn_date=txn.date,
            memo=txn.description,
            lines=[
                {"account_id": debit_acct.id, "debit": amount, "credit": 0, "description": txn.description},
                {"account_id": credit_acct.id, "debit": 0, "credit": amount, "description": txn.description},
            ],
            source_document_id=source_document_id,
        )
        entries.append(je)
    return entries


def get_general_ledger(
    db: Session,
    client_id: int,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> list[dict]:
    """Return all ledger lines for a client, optionally filtered by date range."""
    query = (
        db.query(LedgerLine, JournalEntry, Account)
        .join(JournalEntry, LedgerLine.journal_entry_id == JournalEntry.id)
        .join(Account, LedgerLine.account_id == Account.id)
        .filter(JournalEntry.client_id == client_id)
    )
    if start_date:
        query = query.filter(JournalEntry.date >= start_date)
    if end_date:
        query = query.filter(JournalEntry.date <= end_date)

    query = query.order_by(JournalEntry.date, JournalEntry.id)

    results = []
    for line, je, acct in query.all():
        results.append({
            "date": je.date.isoformat(),
            "journal_entry_id": je.id,
            "memo": je.memo,
            "account_code": acct.code,
            "account_name": acct.name,
            "debit": line.debit,
            "credit": line.credit,
            "description": line.description,
        })
    return results
