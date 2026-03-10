"""Parser for third-party 1099-K data (Toast, Uber, DoorDash, etc.)."""

from app.parsers.base import BaseParser, ParsedTransaction


class ThirdParty1099KParser(BaseParser):
    """
    Handles CSV exports or typed-in 1099-K summary data from platforms like
    Toast, Uber Eats, DoorDash, Grubhub, etc.

    Expected columns vary by platform; the parser tries common patterns.
    """

    document_type = "1099k"

    # Platform detection hints (lowercase filename)
    PLATFORM_MAP = {
        "toast": "Toast POS",
        "uber": "Uber Eats",
        "doordash": "DoorDash",
        "grubhub": "Grubhub",
        "square": "Square",
    }

    DATE_COLS = ("date", "period", "payment date", "settlement date", "payout date")
    GROSS_COLS = ("gross amount", "gross", "total", "amount", "gross payment", "total amount")
    FEE_COLS = ("fees", "commission", "service fee", "platform fee", "total fees")
    NET_COLS = ("net", "net amount", "net payout", "payout")

    def parse(self, raw_bytes: bytes, filename: str) -> list[ParsedTransaction]:
        platform = self._detect_platform(filename)
        rows = self._read_csv_rows(raw_bytes)
        if not rows:
            return []

        headers = {h.lower().strip(): h for h in rows[0].keys()}
        date_col = self._find(headers, self.DATE_COLS)
        gross_col = self._find(headers, self.GROSS_COLS)
        fee_col = self._find(headers, self.FEE_COLS, required=False)
        net_col = self._find(headers, self.NET_COLS, required=False)

        txns: list[ParsedTransaction] = []
        for row in rows:
            try:
                txn_date = self._parse_date(row[date_col])
                gross = self._parse_amount(row[gross_col])

                txns.append(ParsedTransaction(
                    date=txn_date,
                    description=f"{platform} – gross receipts (1099-K)",
                    amount=gross,
                    category="1099k_revenue",
                    meta={"platform": platform},
                ))

                if fee_col and row[fee_col].strip():
                    fee = self._parse_amount(row[fee_col])
                    txns.append(ParsedTransaction(
                        date=txn_date,
                        description=f"{platform} – platform fees",
                        amount=-abs(fee),
                        category="1099k_fees",
                        meta={"platform": platform},
                    ))
            except (ValueError, KeyError):
                continue
        return txns

    def _detect_platform(self, filename: str) -> str:
        lower = filename.lower()
        for key, label in self.PLATFORM_MAP.items():
            if key in lower:
                return label
        return "Third-Party Platform"

    @staticmethod
    def _find(headers: dict, candidates: tuple, required: bool = True) -> str | None:
        for c in candidates:
            if c in headers:
                return headers[c]
        if required:
            raise ValueError(f"Column not found among {candidates}")
        return None
