
# Questions & Assumptions

## 1. Questions for the Council

### Question 1: Duplicate invoice detection

Should the system compare an uploaded invoice against previously processed invoices stored in the application, or is detecting duplicates within a single upload/session sufficient?

**Status:** Awaiting response from the challenge team.

**Assumption:** The application compares each new invoice against previously processed invoices using a persistent SQLite database.

### Question 2: Supported invoice formats

Which invoice formats and languages should the application support?

**Assumption:** The initial version supports PDF invoices containing digitally generated text or scanned images. English-language invoices are the primary test format.

### Question 3: Financial validation rules

Are there specific accounting rules, tax formats, discounts or multiple tax rates that must be supported?

**Assumption:** The initial version checks line-item calculations, subtotal consistency and subtotal plus tax against the total. More complex tax and discount rules require further development.

### Question 4: Unreadable invoice information

What should happen when invoice details are missing, handwritten or difficult to read?

**Assumption:** Unclear or missing information must be checked by a human. The application must not invent missing invoice values.

### Question 5: Approval responsibilities

Who is authorised to approve invoices for payment?

**Assumption:** InvoiceGuard AI does not authorise or initiate payments. A human clerk remains responsible for reviewing and approving invoices.

### Question 6: Data retention and security

How long should invoice records be retained, and what security requirements apply to supplier documents?

**Assumption:** The prototype uses a local SQLite database for demonstration. Production deployment would require appropriate access controls, secure storage, retention policies and data protection measures.

## 2. Assumptions Summary

- PDF is the initial supported upload format.
- Invoices may be digitally generated or scanned.
- Groq AI is used for structured invoice extraction.
- Tesseract OCR is used for scanned PDF pages.
- Previously processed invoices are stored persistently.
- Same vendor and invoice number indicates a high-confidence duplicate.
- Same vendor, date and total with a different invoice number indicates a possible duplicate.
- Missing required fields and confirmed financial inconsistencies result in BLOCK.
- Incomplete financial verification results in REVIEW.
- PASS indicates automated checks passed, not payment authorisation.
- Human verification is required before saving reviewed invoices.
- Synthetic invoices are used for testing.

## 3. Scope and Limitations

This is a prototype intended to demonstrate AI-assisted invoice extraction, validation and duplicate detection.

It is not a replacement for an accounting or payment approval system. Its extraction accuracy depends on document quality, OCR performance and AI interpretation.

Production use would require further security, auditability, accounting-rule coverage and testing with the council's approved documents.
