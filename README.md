# InvoiceGuard AI: Tilak R. 

An AI-powered invoice extraction, validation and duplicate detection system.

## Project Links

- **Live Application:** https://invoiceguard-tilak.streamlit.app/
- **Demo Video:** https://youtu.be/oaOdsFIaQXo
- **GitHub Repository:** https://github.com/RTilak07/InvoiceGuard-AI

---

## The problem, in my words

Accounts teams often receive supplier invoices as digital PDFs or scanned documents. Manually entering invoice details into systems can be time-consuming and may lead to incorrect data entry, calculation mistakes and duplicate payments.

InvoiceGuard AI aims to simplify this process by extracting important information from PDF invoices, checking financial calculations and identifying potential duplicate invoices.

The application helps users identify invoices that can pass automated checks and those that require human verification.

## Questions I asked (and the answers), and questions I'd still ask

I considered the following questions while designing the application:

1. **How should duplicate invoices be detected?**

   The system compares uploaded invoices against previously processed invoices stored in the application's SQLite database.

2. **What should happen when invoice information is missing or unclear?**

   Missing or unclear information should be flagged for human review rather than automatically invented.

3. **Should scanned invoices be supported?**

   Yes. The application uses Tesseract OCR when direct PDF text extraction is insufficient.

4. **Should the system automatically approve invoices for payment?**

   No. The application provides extraction and validation assistance. Final invoice approval remains a human responsibility.

Questions I would still ask:

- Which invoice formats and languages should be officially supported?
- Are there specific financial validation rules used by the accounts team?
- What are the organization's invoice retention and data security requirements?
- Should duplicate detection work across multiple users and departments?
- What cloud database and authentication system should be used in production?

## Assumptions I made

- Uploaded invoices are PDF documents.
- English is the primary invoice language.
- Groq AI is used for structured invoice data extraction.
- Tesseract OCR is used for scanned documents.
- SQLite is sufficient for this prototype's invoice storage.
- Vendor name and invoice number matching identifies a high-confidence duplicate.
- Matching vendor name, invoice date and total amount identifies a possible duplicate requiring manual verification.
- Missing or inconsistent information should not be silently accepted.
- Automated validation results are decision-support indicators, not payment authorization.

## What I built and how to run it

### Features

**1. PDF Invoice Upload**

Users can upload PDF invoices through the Streamlit interface.

**2. Invoice Data Extraction**

The application extracts:
- Vendor name
- Vendor address
- Invoice number
- Invoice date
- Due date
- Currency
- Line item descriptions
- Quantities
- Unit prices
- Line totals
- Subtotal
- Tax amount
- Total amount

**3. AI-Powered Extraction**

Groq AI processes extracted invoice text and returns structured invoice information in JSON format.

**4. OCR Support**

PyMuPDF extracts text directly from digital PDFs. Tesseract OCR is used when a page contains insufficient selectable text.

**5. Financial Validation**

The validation service checks:
- Required invoice fields
- Quantity multiplied by unit price against line-item total
- Sum of line items against subtotal
- Subtotal plus tax against total amount

**6. Duplicate Invoice Detection**

The application supports two duplicate checks:

- **High-confidence duplicate:** Same vendor name and invoice number.
- **Possible duplicate:** Same vendor name, invoice date and total amount, but a different invoice number.

High-confidence duplicates are blocked from being saved. Possible duplicates require human verification.

**7. Human Review**

Users can review and correct extracted information before saving an invoice.

**8. Invoice History**

Previously saved invoices are displayed through the application using SQLite storage.

### Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Web application interface |
| Groq | AI-powered invoice extraction |
| PyMuPDF | PDF text extraction |
| Tesseract OCR | Scanned document text recognition |
| Pydantic | Structured data validation |
| SQLite | Invoice storage and duplicate checking |
| Pandas | Data handling |
| Pytest | Automated testing |
| python-dotenv | Environment configuration |

### Project Structure

```text
InvoiceGuard-AI/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── QUESTIONS_AND_ASSUMPTIONS.md
├── VERIFICATION_LOG.md
│
├── models/
│   └── invoice.py
│
├── services/
│   ├── ai_extractor.py
│   ├── pdf_extractor.py
│   └── validator.py
│
├── database/
│   └── db.py
│
└── tests/
    ├── test_duplicates.py
    └── test_validator.py
```

### Local Setup Instructions

**Prerequisites**

- Python 3.10 or later
- Git
- Tesseract OCR
- Groq API key

**1. Clone the repository**

```bash
git clone https://github.com/RTilak07/InvoiceGuard-AI.git
cd InvoiceGuard-AI
```

**2. Create a virtual environment**

Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Install Tesseract OCR**

Install Tesseract OCR for your operating system.

For Windows, the executable path can be configured in the environment file.

**5. Configure environment variables**

Create a `.env` file in the project root directory.

Add:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

Replace the API key with your own Groq API key.

Never commit your `.env` file or expose your API key publicly.

**6. Run the application**

```bash
streamlit run app.py
```

The application will open in your browser.

**7. Run automated tests**

```bash
python -m pytest -v
```

## How I checked it works

I performed manual testing using sample invoices, including digital and scanned invoice documents.

The following scenarios were tested:

| Test | Scenario | Expected result |
|---|---|---|
| 1 | Valid invoice | PASS |
| 2 | Incorrect invoice total | BLOCK |
| 3 | Scanned invoice with OCR errors | Human review |
| 4 | Exact duplicate invoice | BLOCK |
| 5 | Possible duplicate with different invoice number | REVIEW |

### Automated Testing

Automated tests cover:
- Valid invoice validation
- Incorrect financial totals
- Missing required invoice fields
- Missing financial information
- High-confidence duplicate detection
- Possible duplicate detection
- Different vendor handling
- Empty database initialization

**Automated test result: 8 tests passed.**

For detailed manual testing observations, extraction issues and corrections, see [VERIFICATION_LOG.md](VERIFICATION_LOG.md).

## How I used AI tools

I used AI tools, including ChatGPT, as development assistance during this project.

AI assistance was used for:
- Understanding the problem and planning the application architecture.
- Exploring invoice extraction and validation approaches.
- Generating and improving code.
- Debugging implementation issues.
- Creating test scenarios.
- Improving project documentation.

I reviewed, executed and tested the implementation myself. I remain responsible for the submitted code, its behavior and the documented results.

Groq AI is used within the application to extract structured invoice information from invoice text.

## What I'd do next with more time

- Improve OCR accuracy for low-quality and handwritten invoices.
- Support additional invoice formats and languages.
- Add stronger date, currency, discount and tax validation.
- Improve duplicate detection using normalized invoice identifiers and fuzzy matching.
- Introduce user authentication and role-based access.
- Move from local SQLite storage to a persistent production database.
- Add secure document storage and configurable retention policies.
- Improve error handling, monitoring and automated integration testing.

## Known Limitations

- Extraction accuracy depends on invoice quality and layout.
- OCR may produce incorrect characters or miss information.
- AI-extracted information requires human verification.
- Financial validation currently covers selected arithmetic checks and not every possible invoice rule.
- Duplicate detection depends on the accuracy and normalization of extracted invoice fields.
- SQLite is used for this prototype; cloud-hosted local storage may not persist across application restarts or redeployments.
- Invoice text is sent to the Groq API for extraction. Sensitive production invoices should not be processed without appropriate organizational security and data-handling approval.
- A PASS result does not constitute authorization to pay an invoice.

## Demo

**Live Application:** https://invoiceguard-tilak.streamlit.app/

**Video Demonstration:** https://youtu.be/oaOdsFIaQXo

**GitHub Repository:** https://github.com/RTilak07/InvoiceGuard-AI

---

**Developer:** R Tilak 
**Education:** Computer Science Graduate, CMR University  
**Project:** Associate Developer Hiring Challenge — SmartDocs