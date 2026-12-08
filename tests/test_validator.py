
from models.invoice import Invoice, LineItem
from services.validator import validate_invoice


def create_valid_invoice():
    return Invoice(
        vendor_name="BRIGHT OFFICE SUPPLIES",
        invoice_number="INV-2001",
        invoice_date="02 December 2026",
        currency="INR",
        line_items=[
            LineItem(
                description="Office Chairs",
                quantity=5,
                unit_price="2000.00",
                line_total="10000.00"
            )
        ],
        subtotal="10000.00",
        tax_amount="1800.00",
        total_amount="11800.00"
    )


def test_valid_invoice_passes():
    invoice = create_valid_invoice()

    result = validate_invoice(invoice)

    assert result["status"] == "PASS"
    assert len(result["issues"]) == 0


def test_incorrect_total_is_blocked():
    invoice = create_valid_invoice()
    invoice.total_amount = "12500.00"

    result = validate_invoice(invoice)

    assert result["status"] == "BLOCK"
    assert any(
        "Subtotal plus tax" in issue
        for issue in result["issues"]
    )


def test_missing_invoice_number_is_blocked():
    invoice = create_valid_invoice()
    invoice.invoice_number = None

    result = validate_invoice(invoice)

    assert result["status"] == "BLOCK"
    assert any(
        "Invoice number" in issue
        for issue in result["issues"]
    )


def test_missing_financial_data_requires_review():
    invoice = create_valid_invoice()
    invoice.tax_amount = None

    result = validate_invoice(invoice)

    assert result["status"] == "REVIEW"
    assert len(result["warnings"]) > 0
