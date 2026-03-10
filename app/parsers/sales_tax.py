"""Parser for sales tax report CSVs."""

from app.parsers.base import BaseParser, ParsedTransaction


class SalesTaxParser(BaseParser):
    document_type = "sales_tax"

    DATE_COLS = ("date", "period", "filing date", "period end")
    SALES_COLS = ("taxable sales", "gross sales", "total sales", "sales")
    TAX_COLS = ("tax collected", "sales tax", "tax amount", "tax due")

    def parse(self, raw_bytes: bytes, filename: str) -> list[ParsedTransaction]:
        rows = self._read_csv_rows(raw_bytes)
        if not rows:
            return []

        headers = {h.lower().strip(): h for h in rows[0].keys()}
        date_col = self._find(headers, self.DATE_COLS)
        sales_col = self._find(headers, self.SALES_COLS, required=False)
        tax_col = self._find(headers, self.TAX_COLS)

        txns: list[ParsedTransaction] = []
        for row in rows:
            try:
                txn_date = self._parse_date(row[date_col])
                tax = self._parse_amount(row[tax_col])

                # Sales tax collected is a liability
                txns.append(ParsedTransaction(
                    date=txn_date,
                    description="Sales tax collected",
                    amount=tax,
                    category="sales_tax_liability",
                ))

                if sales_col and row[sales_col].strip():
                    sales = self._parse_amount(row[sales_col])
                    txns.append(ParsedTransaction(
                        date=txn_date,
                        description="Taxable sales revenue",
                        amount=sales,
                        category="sales_revenue",
                    ))
            except (ValueError, KeyError):
                continue
        return txns

    @staticmethod
    def _find(headers: dict, candidates: tuple, required: bool = True) -> str | None:
        for c in candidates:
            if c in headers:
                return headers[c]
        if required:
            raise ValueError(f"Column not found among {candidates}")
        return None
