"""Handle document upload, storage, and retrieval."""

import os
import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.models.document import Document
from app.services.encryption import compute_file_hash, encrypt_file, decrypt_file

ALLOWED = settings.ALLOWED_EXTENSIONS


def _validate_extension(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED:
        raise ValueError(f"File type '{ext}' not allowed. Accepted: {ALLOWED}")
    return ext


def _ensure_upload_dir(client_id: int) -> Path:
    path = Path(settings.UPLOAD_DIR) / str(client_id)
    path.mkdir(parents=True, exist_ok=True)
    return path


async def upload_document(
    db: Session,
    client_id: int,
    file: UploadFile,
    document_type: str,
    period_start: str | None = None,
    period_end: str | None = None,
) -> Document:
    ext = _validate_extension(file.filename)

    raw_data = await file.read()

    # Enforce size limit
    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    if len(raw_data) > max_bytes:
        raise ValueError(f"File exceeds {settings.MAX_FILE_SIZE_MB} MB limit")

    file_hash = compute_file_hash(raw_data)

    # Encrypt and store
    encrypted = encrypt_file(raw_data)
    stored_name = f"{uuid.uuid4().hex}{ext}.enc"
    dest = _ensure_upload_dir(client_id) / stored_name
    dest.write_bytes(encrypted)

    doc = Document(
        client_id=client_id,
        filename=stored_name,
        original_filename=file.filename,
        file_path=str(dest),
        file_hash=file_hash,
        document_type=document_type,
        period_start=period_start,
        period_end=period_end,
        status="uploaded",
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def get_decrypted_content(doc: Document) -> bytes:
    """Read and decrypt a stored document."""
    encrypted = Path(doc.file_path).read_bytes()
    return decrypt_file(encrypted)


def list_documents(db: Session, client_id: int) -> list[Document]:
    return db.query(Document).filter(Document.client_id == client_id).all()
