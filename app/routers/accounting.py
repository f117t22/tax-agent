"""Chart of Accounts, Journal Entries, and General Ledger endpoints."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.accounting import Account
from app.models.client import Client
from app.models.user import User
from app.schemas import (
    AccountCreate,
    AccountResponse,
    JournalEntryCreate,
    JournalEntryResponse,
)
from app.services.auth import get_current_user
from app.services.ledger_service import (
    create_journal_entry,
    get_general_ledger,
    seed_default_accounts,
)

router = APIRouter(prefix="/api/clients/{client_id}", tags=["accounting"])


def _get_client(client_id: int, db: Session, user: User) -> Client:
    client = db.query(Client).filter(Client.id == client_id, Client.user_id == user.id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


# ── Chart of Accounts ────────────────────────────────────────────────

@router.get("/accounts", response_model=list[AccountResponse])
def list_accounts(
    client_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    return db.query(Account).filter(Account.client_id == client_id).order_by(Account.code).all()


@router.post("/accounts", response_model=AccountResponse, status_code=201)
def create_account(
    client_id: int,
    payload: AccountCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    acct = Account(client_id=client_id, **payload.model_dump())
    db.add(acct)
    db.commit()
    db.refresh(acct)
    return acct


@router.post("/accounts/seed-defaults", response_model=list[AccountResponse])
def seed_defaults(
    client_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    return seed_default_accounts(db, client_id)


# ── Journal Entries ──────────────────────────────────────────────────

@router.post("/journal-entries", response_model=JournalEntryResponse, status_code=201)
def post_journal_entry(
    client_id: int,
    payload: JournalEntryCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    try:
        je = create_journal_entry(
            db,
            client_id,
            txn_date=payload.date,
            memo=payload.memo,
            lines=[l.model_dump() for l in payload.lines],
        )
        return je
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# ── General Ledger ───────────────────────────────────────────────────

@router.get("/general-ledger")
def general_ledger(
    client_id: int,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    return get_general_ledger(db, client_id, start_date, end_date)
