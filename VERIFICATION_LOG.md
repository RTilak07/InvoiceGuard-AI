
# InvoiceGuard AI — Verification Log

This document records the manual invoice tests and automated test results performed during development.

All invoices used for manual testing were synthetic examples.

## 1. Manual Invoice Tests

### Test 1 — Clean Digital Invoice

**Invoice:** ABC TECHNOLOGIES PRIVATE LIMITED  
**Invoice Number:** INV-1001

**Scenario:** A digitally generated invoice containing complete information and correct financial calculations.

**Expected result:** PASS

**Actual result:** PASS

**Checks performed:**
- Vendor name extracted.
- Invoice number and date extracted.
- Line-item calculation verified.
- Line-item total matched subtotal.
- Subtotal plus tax matched invoice total.
- Invoice successfully saved to SQLite.

**Outcome:** Successful.

### Test 2 — Incorrect Invoice Total

**Invoice:** GLOBAL ELECTRONICS PRIVATE LIMITED  
**Invoice Number:** INV-4001

**Scenario:** The invoice contained an incorrect total amount.

- Subtotal: 10,000.00
- GST: 1,800.00
- Actual invoice total: 12,500.00
- Expected calculated total: 11,800.00

**Expected result:** BLOCK

**Actual result:** BLOCK

**Checks performed:**
- Required fields were present.
- Line-item calculation matched.
- Line items matched subtotal.
- Subtotal plus tax did not match invoice total.

**Outcome:** The system correctly blocked the invoice.

### Test 3 — Scanned or Photographed Invoice

**Invoice:** BRIGHT OFFICE SUPPLIES  
**Invoice Number:** INV-2001

**Scenario:** A photographed invoice was converted into a PDF and uploaded to test OCR extraction.

**Initial extraction problems:**
- Invoice date contained an incorrectly recognised character.
- Line-item table was not extracted correctly.
- Total amount contained an ambiguous character.

**Human correction:**
- Compared extracted information with the original invoice.
- Corrected the invoice date.
- Corrected line-item information.
- Corrected subtotal, tax and total.

**Expected result:** Human correction and verification required.

**Actual result:** REVIEW initially; corrected information was subsequently saved.

**Outcome:** OCR identified information that required human correction. The invoice was saved after correction.

### Test 4 — Exact Duplicate Invoice

**Invoice:** BRIGHT OFFICE SUPPLIES  
**Invoice Number:** INV-2001

**Scenario:** The same invoice was uploaded again after it had already been saved.

**Expected result:** BLOCK

**Actual result:** BLOCK

**Checks performed:**
- Vendor name matched an existing record.
- Invoice number matched an existing record.
- Existing record ID: 2.
- A second copy was not saved.

**Outcome:** High-confidence duplicate detection worked correctly.

### Test 5 — Possible Duplicate Invoice

**Invoice:** BRIGHT OFFICE SUPPLIES  
**Invoice Number:** INV-2002

**Scenario:** A new invoice used the same vendor, invoice date and total as an existing invoice, but had a different invoice number.

**Existing invoice:** INV-2001  
**New invoice:** INV-2002

**Matching details:**
- Vendor: BRIGHT OFFICE SUPPLIES
- Invoice date: 02 December 2026
- Total: 11,800.00

**Expected result:** REVIEW

**Actual result:** REVIEW

**Checks performed:**
- Required fields were present.
- Line-item calculation matched.
- Line items matched subtotal.
- Subtotal plus tax matched invoice total.
- Possible duplicate warning referenced existing record ID 2.

**Outcome:** The system correctly flagged the invoice for manual verification instead of treating it as an exact duplicate.

## 2. Automated Test Results

Automated tests were executed using:

```bash
python -m pytest -v
```

**Result: 8 tests passed.**

### Validation tests

| Test | Expected behaviour | Result |
|---|---|---|
| Valid invoice | PASS | Passed |
| Incorrect total | BLOCK | Passed |
| Missing invoice number | BLOCK | Passed |
| Missing financial information | REVIEW | Passed |

### Duplicate detection tests

| Test | Expected behaviour | Result |
|---|---|---|
| Same vendor and invoice number | HIGH duplicate | Passed |
| Same vendor, date and total with different invoice number | POSSIBLE duplicate | Passed |
| Different vendor | No duplicate | Passed |
| Database cleanup test | Database reset | Passed |

## 3. Observations and Limitations

- OCR accuracy depends on the quality of the uploaded document.
- Photographed invoices can contain glare, distortion and character recognition errors.
- Human correction was necessary for the photographed invoice.
- AI extraction must not be treated as guaranteed accurate.
- Financial validation depends on the availability and correct extraction of monetary values.
- The current duplicate detection uses exact normalized field comparisons rather than fuzzy matching.
- The application does not authorise payments.

## 4. Overall Verification Summary

The application was manually tested using five invoice scenarios, including an incorrect total, a photographed invoice, an exact duplicate and a possible duplicate.

All eight automated tests passed.

The results demonstrate that the prototype can extract invoice information, identify financial inconsistencies, flag duplicates and require human verification when necessary.
