"""Parser for bank statement CSVs."""

from app.parsers.base import BaseParser, ParsedTransaction


class BankStatementParser(BaseParser):
    document_type = "bank_statement"

    # Expected CSV columns (flexible – tries common header names)
    DATE_COLS = ("date", "posting date", "transaction date", "posted date")
    DESC_COLS = ("description", "memo", "narrative", "details", "transaction description")
    AMOUNT_COLS = ("amount", "transaction amount")
    DEBIT_COLS = ("debit", "withdrawals", "withdrawal")
    CREDIT_COLS = ("credit", "deposits", "deposit")

    def parse(self, raw_bytes: bytes, filename: str) -> list[ParsedTransaction]:
        rows = self._read_csv_rows(raw_bytes)
        if not rows:
            return []

        headers = {h.lower().strip(): h for h in rows[0].keys()}
        date_col = self._find_col(headers, self.DATE_COLS)
        desc_col = self._find_col(headers, self.DESC_COLS)
        amount_col = self._find_col(headers, self.AMOUNT_COLS, required=False)
        debit_col = self._find_col(headers, self.DEBIT_COLS, required=False)
        credit_col = self._find_col(headers, self.CREDIT_COLS, required=False)

        txns: list[ParsedTransaction] = []
        for row in rows:
            try:
                txn_date = self._parse_date(row[date_col])
                desc = row[desc_col].strip()
                if amount_col:
                    amount = self._parse_amount(row[amount_col])
                elif debit_col and credit_col:
                    deb = self._parse_amount(row[debit_col]) if row[debit_col].strip() else 0.0
                    cred = self._parse_amount(row[credit_col]) if row[credit_col].strip() else 0.0
                    amount = cred - deb
                else:
                    continue
                txns.append(ParsedTransaction(date=txn_date, description=desc, amount=amount))
            except (ValueError, KeyError):
                continue
        return txns

    @staticmethod
    def _find_col(headers: dict, candidates: tuple, required: bool = True) -> str | None:
        for c in candidates:
            if c in headers:
                return headers[c]
        if required:
            raise ValueError(f"Could not find column matching {candidates} in {list(headers.values())}")
        return None
