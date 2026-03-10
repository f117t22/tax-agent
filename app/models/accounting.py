"""Chart of Accounts, Journal Entries, and Ledger lines."""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


# ── Chart of Accounts ────────────────────────────────────────────────
class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    code = Column(String, nullable=False)       # e.g. "1000", "4000"
    name = Column(String, nullable=False)       # e.g. "Cash", "Revenue"
    account_type = Column(String, nullable=False)
    # asset, liability, equity, revenue, expense
    sub_type = Column(String, nullable=True)    # current_asset, long_term_liability …
    is_active = Column(Boolean, default=True)

    client = relationship("Client", back_populates="accounts")
    ledger_lines = relationship("LedgerLine", back_populates="account")



# ── Journal Entry (double-entry header) ──────────────────────────────
class JournalEntry(Base):
    __tablename__ = "journal_entries"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    date = Column(Date, nullable=False)
    memo = Column(Text, nullable=True)
    source_document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client", back_populates="journal_entries")
    lines = relationship("LedgerLine", back_populates="journal_entry", cascade="all, delete-orphan")


# ── Ledger Line (individual debit / credit) ──────────────────────────
class LedgerLine(Base):
    __tablename__ = "ledger_lines"

    id = Column(Integer, primary_key=True, index=True)
    journal_entry_id = Column(Integer, ForeignKey("journal_entries.id"), nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    debit = Column(Float, default=0.0)
    credit = Column(Float, default=0.0)
    description = Column(String, nullable=True)

    journal_entry = relationship("JournalEntry", back_populates="lines")
    account = relationship("Account", back_populates="ledger_lines")
