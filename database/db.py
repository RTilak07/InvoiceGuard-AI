
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from models.invoice import Invoice


DB_PATH = Path(__file__).resolve().parent / "invoices.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the invoice table if it does not exist."""

    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT,
                invoice_number TEXT,
                invoice_date TEXT,
                total_amount TEXT,
                currency TEXT,
                invoice_data TEXT NOT NULL,
                reviewed INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)


def normalize(value):
    """Normalize text for duplicate comparisons."""

    if not value:
        return ""

    return " ".join(str(value).lower().split())


def find_duplicate(invoice: Invoice):
    """
    Compare an invoice with previously saved invoices.

    Returns:
        None if no duplicate is found.
        A dictionary describing a possible duplicate otherwise.
    """

    vendor = normalize(invoice.vendor_name)
    invoice_number = normalize(invoice.invoice_number)
    invoice_date = normalize(invoice.invoice_date)
    total = normalize(invoice.total_amount)

    with get_connection() as connection:
        records = connection.execute(
            "SELECT id, vendor_name, invoice_number, "
            "invoice_date, total_amount, currency FROM invoices"
        ).fetchall()

    for record in records:

        existing_vendor = normalize(record["vendor_name"])
        existing_number = normalize(record["invoice_number"])
        existing_date = normalize(record["invoice_date"])
        existing_total = normalize(record["total_amount"])

        # High-confidence duplicate:
        # Same vendor and invoice number.
        if vendor and invoice_number:
            if (
                vendor == existing_vendor
                and invoice_number == existing_number
            ):
                return {
                    "type": "HIGH",
                    "invoice_id": record["id"],
                    "message": "Same vendor and invoice number already exist."
                }

        # Possible duplicate:
        # Same vendor, invoice date and total.
        if vendor and invoice_date and total:
            if (
                vendor == existing_vendor
                and invoice_date == existing_date
                and total == existing_total
            ):
                return {
                    "type": "POSSIBLE",
                    "invoice_id": record["id"],
                    "message": (
                        "Another invoice has the same vendor, date "
                        "and total. Please verify manually."
                    )
                }

    return None


def save_invoice(invoice: Invoice, reviewed=False):
    """Save extracted invoice information."""

    invoice_data = invoice.model_dump()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO invoices (
                vendor_name,
                invoice_number,
                invoice_date,
                total_amount,
                currency,
                invoice_data,
                reviewed,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                invoice.vendor_name,
                invoice.invoice_number,
                invoice.invoice_date,
                invoice.total_amount,
                invoice.currency,
                json.dumps(invoice_data),
                int(reviewed),
                datetime.now(timezone.utc).isoformat()
            )
        )

        return cursor.lastrowid


def mark_invoice_reviewed(invoice_id: int):
    """Mark a saved invoice as human-reviewed."""

    with get_connection() as connection:
        connection.execute(
            "UPDATE invoices SET reviewed = 1 WHERE id = ?",
            (invoice_id,)
        )


def get_all_invoices():
    """Return invoice history, newest first."""

    with get_connection() as connection:
        records = connection.execute(
            "SELECT * FROM invoices ORDER BY id DESC"
        ).fetchall()

    return [dict(record) for record in records]


# Initialize the database when this module is imported.
initialize_database()
