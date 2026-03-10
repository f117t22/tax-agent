"""Pydantic request/response schemas."""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


# ── Auth ─────────────────────────────────────────────────────────────
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    firm_name: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    firm_name: Optional[str]
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Client ───────────────────────────────────────────────────────────
class ClientCreate(BaseModel):
    name: str
    business_type: Optional[str] = None
    ein: Optional[str] = None
    address: Optional[str] = None


class ClientResponse(BaseModel):
    id: int
    user_id: int
    name: str
    business_type: Optional[str]
    ein: Optional[str]
    address: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Document ─────────────────────────────────────────────────────────
class DocumentResponse(BaseModel):
    id: int
    client_id: int
    original_filename: str
    document_type: str
    period_start: Optional[str]
    period_end: Optional[str]
    status: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}


# ── Account ──────────────────────────────────────────────────────────
class AccountCreate(BaseModel):
    code: str
    name: str
    account_type: str
    sub_type: Optional[str] = None


class AccountResponse(BaseModel):
    id: int
    client_id: int
    code: str
    name: str
    account_type: str
    sub_type: Optional[str]
    is_active: bool

    model_config = {"from_attributes": True}


# ── Journal Entry ────────────────────────────────────────────────────
class LedgerLineCreate(BaseModel):
    account_id: int
    debit: float = 0.0
    credit: float = 0.0
    description: Optional[str] = ""


class JournalEntryCreate(BaseModel):
    date: date
    memo: Optional[str] = None
    lines: list[LedgerLineCreate]


class LedgerLineResponse(BaseModel):
    id: int
    account_id: int
    debit: float
    credit: float
    description: Optional[str]

    model_config = {"from_attributes": True}


class JournalEntryResponse(BaseModel):
    id: int
    client_id: int
    date: date
    memo: Optional[str]
    source_document_id: Optional[int]
    created_at: datetime
    lines: list[LedgerLineResponse] = []

    model_config = {"from_attributes": True}
