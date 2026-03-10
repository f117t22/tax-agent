"""Tests for accounting (chart of accounts, journal entries, ledger, reports)."""

import io


def _create_client(auth_client):
    resp = auth_client.post("/api/clients/", json={"name": "Acme Restaurant"})
    return resp.json()["id"]


def test_chart_of_accounts_seeded(auth_client):
    cid = _create_client(auth_client)
    resp = auth_client.get(f"/api/clients/{cid}/accounts")
    assert resp.status_code == 200
    accounts = resp.json()
    assert len(accounts) > 10  # default COA has ~20 accounts
    codes = [a["code"] for a in accounts]
    assert "1000" in codes  # Cash
    assert "4000" in codes  # Sales Revenue


def test_create_custom_account(auth_client):
    cid = _create_client(auth_client)
    resp = auth_client.post(f"/api/clients/{cid}/accounts", json={
        "code": "7000",
        "name": "Marketing Expense",
        "account_type": "expense",
    })
    assert resp.status_code == 201
    assert resp.json()["code"] == "7000"


def test_journal_entry_balanced(auth_client):
    cid = _create_client(auth_client)
    accounts = auth_client.get(f"/api/clients/{cid}/accounts").json()
    cash_id = next(a["id"] for a in accounts if a["code"] == "1000")
    rev_id = next(a["id"] for a in accounts if a["code"] == "4000")

    resp = auth_client.post(f"/api/clients/{cid}/journal-entries", json={
        "date": "2025-01-15",
        "memo": "Cash sale",
        "lines": [
            {"account_id": cash_id, "debit": 1000.0, "credit": 0},
            {"account_id": rev_id, "debit": 0, "credit": 1000.0},
        ]
    })
    assert resp.status_code == 201


def test_journal_entry_unbalanced(auth_client):
    cid = _create_client(auth_client)
    accounts = auth_client.get(f"/api/clients/{cid}/accounts").json()
    cash_id = next(a["id"] for a in accounts if a["code"] == "1000")

    resp = auth_client.post(f"/api/clients/{cid}/journal-entries", json={
        "date": "2025-01-15",
        "memo": "Bad entry",
        "lines": [
            {"account_id": cash_id, "debit": 500.0, "credit": 0},
        ]
    })
    assert resp.status_code == 400


def test_general_ledger(auth_client):
    cid = _create_client(auth_client)
    accounts = auth_client.get(f"/api/clients/{cid}/accounts").json()
    cash_id = next(a["id"] for a in accounts if a["code"] == "1000")
    rev_id = next(a["id"] for a in accounts if a["code"] == "4000")

    auth_client.post(f"/api/clients/{cid}/journal-entries", json={
        "date": "2025-01-15",
        "memo": "Sale 1",
        "lines": [
            {"account_id": cash_id, "debit": 500.0, "credit": 0},
            {"account_id": rev_id, "debit": 0, "credit": 500.0},
        ]
    })

    resp = auth_client.get(f"/api/clients/{cid}/general-ledger")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2


def test_upload_and_parse_bank_statement(auth_client):
    cid = _create_client(auth_client)
    csv_content = b"Date,Description,Amount\n01/15/2025,Customer payment,2500.00\n01/16/2025,Rent payment,-1500.00\n"

    resp = auth_client.post(
        f"/api/clients/{cid}/documents/upload",
        files={"file": ("bank_jan.csv", io.BytesIO(csv_content), "text/csv")},
        data={"document_type": "bank_statement", "period_start": "2025-01-01", "period_end": "2025-01-31"},
    )
    assert resp.status_code == 201
    doc_id = resp.json()["id"]

    parse_resp = auth_client.post(f"/api/clients/{cid}/documents/{doc_id}/parse")
    assert parse_resp.status_code == 200
    assert parse_resp.json()["transactions_found"] == 2
    assert parse_resp.json()["journal_entries_created"] == 2


def test_balance_sheet_report(auth_client):
    cid = _create_client(auth_client)
    accounts = auth_client.get(f"/api/clients/{cid}/accounts").json()
    cash_id = next(a["id"] for a in accounts if a["code"] == "1000")
    rev_id = next(a["id"] for a in accounts if a["code"] == "4000")

    auth_client.post(f"/api/clients/{cid}/journal-entries", json={
        "date": "2025-06-01",
        "memo": "Revenue",
        "lines": [
            {"account_id": cash_id, "debit": 10000.0, "credit": 0},
            {"account_id": rev_id, "debit": 0, "credit": 10000.0},
        ]
    })

    resp = auth_client.get(f"/api/clients/{cid}/reports/balance-sheet", params={"as_of_date": "2025-12-31"})
    assert resp.status_code == 200
    bs = resp.json()
    assert bs["is_balanced"] is True
    assert bs["total_assets"] == 10000.0


def test_income_statement_report(auth_client):
    cid = _create_client(auth_client)
    accounts = auth_client.get(f"/api/clients/{cid}/accounts").json()
    cash_id = next(a["id"] for a in accounts if a["code"] == "1000")
    rev_id = next(a["id"] for a in accounts if a["code"] == "4000")
    exp_id = next(a["id"] for a in accounts if a["code"] == "6200")  # Rent

    # Revenue entry
    auth_client.post(f"/api/clients/{cid}/journal-entries", json={
        "date": "2025-03-01",
        "memo": "March revenue",
        "lines": [
            {"account_id": cash_id, "debit": 8000.0, "credit": 0},
            {"account_id": rev_id, "debit": 0, "credit": 8000.0},
        ]
    })
    # Expense entry
    auth_client.post(f"/api/clients/{cid}/journal-entries", json={
        "date": "2025-03-01",
        "memo": "March rent",
        "lines": [
            {"account_id": exp_id, "debit": 3000.0, "credit": 0},
            {"account_id": cash_id, "debit": 0, "credit": 3000.0},
        ]
    })

    resp = auth_client.get(f"/api/clients/{cid}/reports/income-statement", params={
        "start_date": "2025-01-01", "end_date": "2025-12-31",
    })
    assert resp.status_code == 200
    pl = resp.json()
    assert pl["total_revenue"] == 8000.0
    assert pl["total_expenses"] == 3000.0
    assert pl["net_income"] == 5000.0
