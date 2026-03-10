"""Financial report endpoints."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.client import Client
from app.models.user import User
from app.reports.balance_sheet import generate_balance_sheet
from app.reports.general_ledger_report import generate_general_ledger_report
from app.reports.income_statement import generate_income_statement
from app.services.auth import get_current_user

router = APIRouter(prefix="/api/clients/{client_id}/reports", tags=["reports"])


def _get_client(client_id: int, db: Session, user: User) -> Client:
    client = db.query(Client).filter(Client.id == client_id, Client.user_id == user.id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


@router.get("/balance-sheet")
def balance_sheet(
    client_id: int,
    as_of_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    return generate_balance_sheet(db, client_id, as_of_date)


@router.get("/income-statement")
def income_statement(
    client_id: int,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    return generate_income_statement(db, client_id, start_date, end_date)


@router.get("/general-ledger")
def general_ledger_report(
    client_id: int,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    return generate_general_ledger_report(db, client_id, start_date, end_date)
