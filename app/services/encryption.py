"""File encryption / decryption using Fernet (AES-128-CBC)."""

import base64
import os

from cryptography.fernet import Fernet

from app.config import settings


def _get_fernet() -> Fernet:
    key = settings.FILE_ENCRYPTION_KEY
    if not key:
        # Auto-generate and warn – in production this MUST come from env/secrets manager
        key = Fernet.generate_key().decode()
        settings.FILE_ENCRYPTION_KEY = key
    return Fernet(key.encode() if isinstance(key, str) else key)


def encrypt_file(data: bytes) -> bytes:
    """Encrypt raw file bytes and return ciphertext."""
    return _get_fernet().encrypt(data)


def decrypt_file(token: bytes) -> bytes:
    """Decrypt ciphertext and return original file bytes."""
    return _get_fernet().decrypt(token)


def compute_file_hash(data: bytes) -> str:
    """SHA-256 hex digest of raw file content."""
    import hashlib
    return hashlib.sha256(data).hexdigest()
