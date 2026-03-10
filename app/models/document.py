"""Uploaded document metadata."""

from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text

from app.database import Base
from sqlalchemy.orm import relationship


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)  # encrypted file location
    file_hash = Column(String, nullable=False)  # SHA-256 of original
    document_type = Column(String, nullable=False)
    # bank_statement, credit_card_statement, payroll, sales_tax,
    # 1099k_toast, 1099k_uber, 1099k_doordash, 1099k_other
    period_start = Column(String, nullable=True)  # YYYY-MM-DD
    period_end = Column(String, nullable=True)
    status = Column(String, default="uploaded")  # uploaded, parsed, reviewed, error
    parse_notes = Column(Text, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client", back_populates="documents")
