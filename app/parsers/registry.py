"""Central registry that maps document_type → parser."""

from app.parsers.bank_statement import BankStatementParser
from app.parsers.credit_card import CreditCardParser
from app.parsers.payroll import PayrollParser
from app.parsers.sales_tax import SalesTaxParser
from app.parsers.third_party_1099k import ThirdParty1099KParser

PARSER_REGISTRY = {
    "bank_statement": BankStatementParser(),
    "credit_card_statement": CreditCardParser(),
    "payroll": PayrollParser(),
    "sales_tax": SalesTaxParser(),
    "1099k_toast": ThirdParty1099KParser(),
    "1099k_uber": ThirdParty1099KParser(),
    "1099k_doordash": ThirdParty1099KParser(),
    "1099k_other": ThirdParty1099KParser(),
}


def get_parser(document_type: str):
    parser = PARSER_REGISTRY.get(document_type)
    if parser is None:
        raise ValueError(f"No parser registered for document type '{document_type}'")
    return parser
