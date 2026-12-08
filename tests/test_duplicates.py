
import database.db as invoice_db
from models.invoice import Invoice
import pytest


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test_invoices.db"

    monkeypatch.setattr(invoice_db, "DB_PATH", test_db_path)
    invoice_db.initialize_database()

    return test_db_path


def create_invoice(
    vendor="BRIGHT OFFICE SUPPLIES",
    invoice_number="INV-2001",
    invoice_date="02 December 2026",
    total_amount="11800.00"
):
    return Invoice(
        vendor_name=vendor,
        invoice_number=invoice_number,
        invoice_date=invoice_date,
        total_amount=total_amount,
        currency="INR"
    )


def test_high_duplicate_detection(test_database):
    existing = create_invoice()
    invoice_db.save_invoice(existing)

    duplicate = create_invoice()
    result = invoice_db.find_duplicate(duplicate)

    assert result is not None
    assert result["type"] == "HIGH"


def test_possible_duplicate_detection(test_database):
    existing = create_invoice()
    invoice_db.save_invoice(existing)

    possible_duplicate = create_invoice(
        invoice_number="INV-2002"
    )

    result = invoice_db.find_duplicate(possible_duplicate)

    assert result is not None
    assert result["type"] == "POSSIBLE"


def test_different_vendor_is_not_duplicate(test_database):
    existing = create_invoice()
    invoice_db.save_invoice(existing)

    different_vendor = create_invoice(
        vendor="GLOBAL ELECTRONICS PRIVATE LIMITED",
        invoice_number="INV-4001"
    )

    result = invoice_db.find_duplicate(different_vendor)

    assert result is None


def test_database_starts_empty(test_database):
    records = invoice_db.get_all_invoices()

    assert records == []
