"""Tests for document parsers."""

from app.parsers.bank_statement import BankStatementParser
from app.parsers.credit_card import CreditCardParser
from app.parsers.payroll import PayrollParser
from app.parsers.sales_tax import SalesTaxParser
from app.parsers.third_party_1099k import ThirdParty1099KParser


def test_bank_statement_parser():
    csv_data = b"Date,Description,Amount\n01/15/2025,Deposit from customer,1500.00\n01/16/2025,Office rent,-2000.00\n"
    parser = BankStatementParser()
    txns = parser.parse(csv_data, "bank.csv")
    assert len(txns) == 2
    assert txns[0].amount == 1500.00
    assert txns[1].amount == -2000.00


def test_bank_statement_debit_credit_cols():
    csv_data = b"Date,Description,Debit,Credit\n01/15/2025,Wire payment,500.00,\n01/16/2025,Client deposit,,3000.00\n"
    parser = BankStatementParser()
    txns = parser.parse(csv_data, "bank.csv")
    assert len(txns) == 2
    assert txns[0].amount == -500.00
    assert txns[1].amount == 3000.00


def test_credit_card_parser():
    csv_data = b"Transaction Date,Description,Amount\n02/01/2025,Staples Office Supplies,125.50\n02/02/2025,Delta Airlines,450.00\n"
    parser = CreditCardParser()
    txns = parser.parse(csv_data, "cc.csv")
    assert len(txns) == 2
    assert txns[0].amount == -125.50
    assert txns[0].category == "credit_card_expense"


def test_payroll_parser():
    csv_data = b"Pay Date,Employee,Gross Pay,Total Taxes,Net Pay\n01/31/2025,John Smith,5000.00,1250.00,3750.00\n"
    parser = PayrollParser()
    txns = parser.parse(csv_data, "payroll.csv")
    assert len(txns) == 2  # gross wages + tax
    assert txns[0].category == "payroll_expense"
    assert txns[1].category == "payroll_tax"


def test_sales_tax_parser():
    csv_data = b"Date,Taxable Sales,Tax Collected\n03/31/2025,50000.00,4375.00\n"
    parser = SalesTaxParser()
    txns = parser.parse(csv_data, "sales_tax.csv")
    assert len(txns) == 2
    assert txns[0].category == "sales_tax_liability"
    assert txns[1].category == "sales_revenue"


def test_1099k_toast_parser():
    csv_data = b"Date,Gross Amount,Fees,Net Amount\n01/31/2025,25000.00,750.00,24250.00\n"
    parser = ThirdParty1099KParser()
    txns = parser.parse(csv_data, "toast_1099k.csv")
    assert len(txns) == 2
    assert txns[0].category == "1099k_revenue"
    assert txns[0].meta["platform"] == "Toast POS"
    assert txns[1].category == "1099k_fees"


def test_1099k_doordash_parser():
    csv_data = b"Date,Gross Amount,Fees\n02/28/2025,12000.00,1800.00\n"
    parser = ThirdParty1099KParser()
    txns = parser.parse(csv_data, "doordash_data.csv")
    assert len(txns) == 2
    assert txns[0].meta["platform"] == "DoorDash"


def test_1099k_uber_parser():
    csv_data = b"Date,Gross Amount,Fees\n02/28/2025,8000.00,1200.00\n"
    parser = ThirdParty1099KParser()
    txns = parser.parse(csv_data, "uber_eats_report.csv")
    assert len(txns) == 2
    assert txns[0].meta["platform"] == "Uber Eats"
