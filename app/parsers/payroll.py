"""Parser for payroll report CSVs."""

from app.parsers.base import BaseParser, ParsedTransaction


class PayrollParser(BaseParser):
    document_type = "payroll"

    DATE_COLS = ("pay date", "date", "check date", "period end")
    EMP_COLS = ("employee", "employee name", "name")
    GROSS_COLS = ("gross pay", "gross", "gross wages", "total gross")
    NET_COLS = ("net pay", "net", "net wages", "total net")
    TAX_COLS = ("total taxes", "taxes", "tax withholding", "total tax")

    def parse(self, raw_bytes: bytes, filename: str) -> list[ParsedTransaction]:
        rows = self._read_csv_rows(raw_bytes)
        if not rows:
            return []

        headers = {h.lower().strip(): h for h in rows[0].keys()}
        date_col = self._find(headers, self.DATE_COLS)
        emp_col = self._find(headers, self.EMP_COLS, required=False)
        gross_col = self._find(headers, self.GROSS_COLS)
        tax_col = self._find(headers, self.TAX_COLS, required=False)
        net_col = self._find(headers, self.NET_COLS, required=False)

        txns: list[ParsedTransaction] = []
        for row in rows:
            try:
                txn_date = self._parse_date(row[date_col])
                emp = row[emp_col].strip() if emp_col else "Payroll"
                gross = self._parse_amount(row[gross_col])

                # Gross wages expense
                txns.append(ParsedTransaction(
                    date=txn_date,
                    description=f"Gross wages – {emp}",
                    amount=-abs(gross),
                    category="payroll_expense",
                ))

                # Tax withholding liability
                if tax_col and row[tax_col].strip():
                    tax = self._parse_amount(row[tax_col])
                    txns.append(ParsedTransaction(
                        date=txn_date,
                        description=f"Payroll tax withholding – {emp}",
                        amount=-abs(tax),
                        category="payroll_tax",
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
