"""Base parser interface and common helpers."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from datetime import date
from typing import Optional


@dataclass
class ParsedTransaction:
    date: date
    description: str
    amount: float  # positive = income/deposit, negative = expense/withdrawal
    category: Optional[str] = None
    reference: Optional[str] = None
    meta: dict = field(default_factory=dict)


class BaseParser:
    """Subclass and implement `parse` for each document type."""

    document_type: str = "generic"

    def parse(self, raw_bytes: bytes, filename: str) -> list[ParsedTransaction]:
        raise NotImplementedError

    # ── CSV helper ────────────────────────────────────────────────────
    @staticmethod
    def _read_csv_rows(raw: bytes) -> list[dict]:
        text = raw.decode("utf-8", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        return list(reader)

    @staticmethod
    def _parse_amount(value: str) -> float:
        """Strip currency symbols and parse to float."""
        cleaned = value.replace("$", "").replace(",", "").replace(" ", "").strip()
        if cleaned.startswith("(") and cleaned.endswith(")"):
            cleaned = "-" + cleaned[1:-1]
        return float(cleaned)

    @staticmethod
    def _parse_date(value: str) -> date:
        """Try common date formats."""
        from datetime import datetime as dt
        for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%m-%d-%Y", "%m/%d/%y", "%Y/%m/%d"):
            try:
                return dt.strptime(value.strip(), fmt).date()
            except ValueError:
                continue
        raise ValueError(f"Cannot parse date: {value}")
