"""Document upload and parsing endpoints."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.client import Client
from app.models.user import User
from app.schemas import DocumentResponse
from app.services.auth import get_current_user
from app.services.document_service import (
    get_decrypted_content,
    list_documents,
    upload_document,
)
from app.parsers.registry import get_parser
from app.services.ledger_service import auto_post_transactions

router = APIRouter(prefix="/api/clients/{client_id}/documents", tags=["documents"])


def _get_client(client_id: int, db: Session, user: User) -> Client:
    client = db.query(Client).filter(Client.id == client_id, Client.user_id == user.id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload(
    client_id: int,
    file: UploadFile = File(...),
    document_type: str = Form(...),
    period_start: str = Form(None),
    period_end: str = Form(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    Upload a document securely.

    document_type must be one of:
    bank_statement, credit_card_statement, payroll, sales_tax,
    1099k_toast, 1099k_uber, 1099k_doordash, 1099k_other
    """
    _get_client(client_id, db, user)

    try:
        doc = await upload_document(
            db, client_id, file, document_type, period_start, period_end
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return doc


@router.get("/", response_model=list[DocumentResponse])
def list_docs(
    client_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    _get_client(client_id, db, user)
    return list_documents(db, client_id)


@router.post("/{document_id}/parse")
def parse_document(
    client_id: int,
    document_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Parse an uploaded document and auto-post journal entries."""
    _get_client(client_id, db, user)

    from app.models.document import Document

    doc = db.query(Document).filter(
        Document.id == document_id, Document.client_id == client_id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        parser = get_parser(doc.document_type)
        raw = get_decrypted_content(doc)
        transactions = parser.parse(raw, doc.original_filename)

        entries = auto_post_transactions(db, client_id, transactions, source_document_id=doc.id)

        doc.status = "parsed"
        doc.parse_notes = f"Parsed {len(transactions)} transactions, created {len(entries)} journal entries"
        db.commit()

        return {
            "document_id": doc.id,
            "transactions_found": len(transactions),
            "journal_entries_created": len(entries),
            "status": doc.status,
        }
    except Exception as e:
        doc.status = "error"
        doc.parse_notes = str(e)
        db.commit()
        raise HTTPException(status_code=422, detail=str(e))
