
from decimal import Decimal, InvalidOperation

from models.invoice import Invoice


def parse_money(value):
    """Convert a monetary string into Decimal safely."""

    if value is None:
        return None

    cleaned = str(value).strip()
    cleaned = cleaned.replace(",", "")
    cleaned = cleaned.replace("₹", "")
    cleaned = cleaned.replace("$", "")
    cleaned = cleaned.replace("€", "")
    cleaned = cleaned.replace("£", "")

    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None


def validate_invoice(invoice: Invoice) -> dict:
    """
    Validate invoice fields and financial calculations.
    """

    issues = []
    warnings = []
    passed_checks = []

    # 1. Check essential invoice fields
    required_fields = {
        "Vendor name": invoice.vendor_name,
        "Invoice number": invoice.invoice_number,
        "Invoice date": invoice.invoice_date,
        "Total amount": invoice.total_amount,
    }

    for field_name, value in required_fields.items():
        if not value:
            issues.append(f"Missing required field: {field_name}")
        else:
            passed_checks.append(f"{field_name} is present")

    # 2. Validate line item calculations
    for index, item in enumerate(invoice.line_items, start=1):

        quantity = item.quantity
        unit_price = parse_money(item.unit_price)
        line_total = parse_money(item.line_total)

        if quantity is not None and unit_price is not None and line_total is not None:
            expected_total = Decimal(str(quantity)) * unit_price

            if abs(expected_total - line_total) > Decimal("0.01"):
                issues.append(
                    f"Line item {index}: quantity × unit price "
                    f"does not match line total."
                )
            else:
                passed_checks.append(
                    f"Line item {index} calculation matches"
                )

    # 3. Check line items against subtotal
    subtotal = parse_money(invoice.subtotal)

    line_totals = [
        parse_money(item.line_total)
        for item in invoice.line_items
    ]

    if invoice.line_items and subtotal is not None and all(
        amount is not None for amount in line_totals
    ):
        calculated_subtotal = sum(
            line_totals, Decimal("0")
        )

        if abs(calculated_subtotal - subtotal) > Decimal("0.01"):
            issues.append(
                "Sum of line items does not match invoice subtotal."
            )
        else:
            passed_checks.append("Line items match subtotal")

    elif invoice.line_items:
        warnings.append(
            "Could not fully verify line items against subtotal."
        )

    # 4. Check subtotal + tax against total
    tax = parse_money(invoice.tax_amount)
    total = parse_money(invoice.total_amount)

    if subtotal is not None and tax is not None and total is not None:

        expected_total = subtotal + tax

        if abs(expected_total - total) > Decimal("0.01"):
            issues.append(
                "Subtotal plus tax does not match invoice total."
            )
        else:
            passed_checks.append(
                "Subtotal plus tax matches invoice total"
            )
    else:
        warnings.append(
            "Could not verify subtotal, tax and total together."
        )

    # 5. Determine final status
    if issues:
        status = "BLOCK"
    elif warnings:
        status = "REVIEW"
    else:
        status = "PASS"

    return {
        "status": status,
        "issues": issues,
        "warnings": warnings,
        "passed_checks": passed_checks,
    }
