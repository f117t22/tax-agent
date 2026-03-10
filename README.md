# CPA Bookkeeping Tool

Secure bookkeeping tool for CPAs to upload client documents, auto-parse transactions, and generate financial reports.

## Features

- **Secure Document Upload** – AES-encrypted storage for bank statements, credit card statements, payroll, sales tax, and 1099-K documents (Toast, Uber, DoorDash, etc.)
- **Auto-Parsing** – CSV parsers extract transactions from uploaded documents
- **Double-Entry Accounting** – Full chart of accounts, journal entries, and general ledger
- **Financial Reports** – Balance Sheet, Income Statement, General Ledger report
- **JWT Authentication** – Secure CPA login with per-user client isolation

## Quick Start

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API docs: `http://localhost:8000/docs`

## Running Tests

```bash
pytest tests/ -v
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/auth/register` | Register a CPA account |
| POST | `/api/auth/login` | Login and get JWT token |
| POST | `/api/clients/` | Create a client |
| GET | `/api/clients/` | List your clients |
| POST | `/api/clients/{id}/documents/upload` | Upload a document |
| POST | `/api/clients/{id}/documents/{doc_id}/parse` | Parse and auto-post |
| GET | `/api/clients/{id}/accounts` | Chart of Accounts |
| POST | `/api/clients/{id}/journal-entries` | Manual journal entry |
| GET | `/api/clients/{id}/general-ledger` | General Ledger |
| GET | `/api/clients/{id}/reports/balance-sheet` | Balance Sheet |
| GET | `/api/clients/{id}/reports/income-statement` | Income Statement |
| GET | `/api/clients/{id}/reports/general-ledger` | GL Detail Report |
