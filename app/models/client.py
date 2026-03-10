"""Client (business / individual the CPA is serving)."""

from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    business_type = Column(String, nullable=True)  # LLC, S-Corp, Sole Prop, etc.
    ein = Column(String, nullable=True)
    address = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship("Document", back_populates="client")
    accounts = relationship("Account", back_populates="client")
    journal_entries = relationship("JournalEntry", back_populates="client")
