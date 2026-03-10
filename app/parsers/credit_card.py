"""Parser for credit card statement CSVs."""

from app.parsers.base import BaseParser, ParsedTransaction


class CreditCardParser(BaseParser):
    document_type = "credit_card_statement"

    DATE_COLS = ("date", "transaction date", "posting date", "post date")
    DESC_COLS = ("description", "merchant", "name", "memo")
    AMOUNT_COLS = ("amount", "transaction amount", "charge")

    def parse(self, raw_bytes: bytes, filename: str) -> list[ParsedTransaction]:
        rows = self._read_csv_rows(raw_bytes)
        if not rows:
            return []

        headers = {h.lower().strip(): h for h in rows[0].keys()}
        date_col = self._find(headers, self.DATE_COLS)
        desc_col = self._find(headers, self.DESC_COLS)
        amt_col = self._find(headers, self.AMOUNT_COLS)

        txns: list[ParsedTransaction] = []
        for row in rows:
            try:
                txn_date = self._parse_date(row[date_col])
                desc = row[desc_col].strip()
                amount = self._parse_amount(row[amt_col])
                # Credit card charges are expenses (negative)
                txns.append(ParsedTransaction(
                    date=txn_date,
                    description=desc,
                    amount=-abs(amount),
                    category="credit_card_expense",
                ))
            except (ValueError, KeyError):
                continue
        return txns

    @staticmethod
    def _find(headers: dict, candidates: tuple) -> str:
        for c in candidates:
            if c in headers:
                return headers[c]
        raise ValueError(f"Column not found among {candidates}")
