
import streamlit as st
import pandas as pd

from models.invoice import Invoice, LineItem
from services.pdf_extractor import extract_text_from_pdf
from services.ai_extractor import extract_invoice_data
from services.validator import validate_invoice
from database.db import (
    find_duplicate,
    save_invoice,
    get_all_invoices,
)


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="InvoiceGuard AI",
    page_icon="🧾",
    layout="wide"
)


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "invoice": None,
    "source_text": "",
    "filename": "",
    "validation": None,
    "duplicate": None,
    "final_status": None,
    "validation_ready": False,
    "saved_record_id": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# HEADER
# =====================================================

st.title("🧾 InvoiceGuard AI")

st.caption(
    "AI-powered invoice extraction, financial verification "
    "and duplicate detection."
)

st.divider()


# =====================================================
# NAVIGATION
# =====================================================

upload_tab, history_tab = st.tabs(
    ["📤 Process Invoice", "📚 Invoice History"]
)


# =====================================================
# PROCESS INVOICE
# =====================================================

with upload_tab:

    st.subheader("Upload Supplier Invoice")

    uploaded_file = st.file_uploader(
        "Choose a PDF invoice",
        type=["pdf"],
        key="invoice_uploader"
    )

    if uploaded_file:

        st.info(f"Selected file: {uploaded_file.name}")

        if st.button(
            "Extract Invoice Information",
            type="primary"
        ):

            try:
                # Reset previous invoice results
                st.session_state.invoice = None
                st.session_state.validation = None
                st.session_state.duplicate = None
                st.session_state.final_status = None
                st.session_state.validation_ready = False
                st.session_state.saved_record_id = None

                pdf_bytes = uploaded_file.getvalue()

                with st.spinner("Extracting PDF text..."):
                    source_text = extract_text_from_pdf(pdf_bytes)

                with st.spinner("Groq AI is extracting invoice details..."):
                    invoice = extract_invoice_data(source_text)

                st.session_state.invoice = invoice
                st.session_state.source_text = source_text
                st.session_state.filename = uploaded_file.name

                st.success(
                    "Invoice information extracted successfully!"
                )

            except Exception as error:
                st.error(f"Extraction failed: {error}")


    # =================================================
    # REVIEW FORM
    # =================================================

    if st.session_state.invoice is not None:

        invoice = st.session_state.invoice

        st.divider()

        st.subheader("Review Extracted Information")

        st.info(
            "AI-extracted information must be checked against "
            "the original invoice before saving."
        )

        with st.form("invoice_review_form"):

            col1, col2 = st.columns(2)

            with col1:

                vendor_name = st.text_input(
                    "Vendor name",
                    value=invoice.vendor_name or ""
                )

                invoice_number = st.text_input(
                    "Invoice number",
                    value=invoice.invoice_number or ""
                )

                invoice_date = st.text_input(
                    "Invoice date",
                    value=invoice.invoice_date or ""
                )

            with col2:

                vendor_address = st.text_input(
                    "Vendor address",
                    value=invoice.vendor_address or ""
                )

                due_date = st.text_input(
                    "Due date",
                    value=invoice.due_date or ""
                )

                currency = st.text_input(
                    "Currency",
                    value=invoice.currency or ""
                )

            st.markdown("### Line Items")

            line_items_data = [
                item.model_dump()
                for item in invoice.line_items
            ]

            items_dataframe = pd.DataFrame(
                line_items_data,
                columns=[
                    "description",
                    "quantity",
                    "unit_price",
                    "line_total"
                ]
            )

            edited_items = st.data_editor(
                items_dataframe,
                num_rows="dynamic",
                use_container_width=True
            )

            st.markdown("### Financial Details")

            col3, col4, col5 = st.columns(3)

            with col3:

                subtotal = st.text_input(
                    "Subtotal",
                    value=invoice.subtotal or ""
                )

            with col4:

                tax_amount = st.text_input(
                    "Tax amount",
                    value=invoice.tax_amount or ""
                )

            with col5:

                total_amount = st.text_input(
                    "Total amount",
                    value=invoice.total_amount or ""
                )

            notes = st.text_area(
                "Extraction notes",
                value="\n".join(invoice.extraction_notes)
            )

            confirmed = st.checkbox(
                "I have compared the extracted information "
                "with the original invoice."
            )

            submitted = st.form_submit_button(
                "Validate Invoice",
                type="primary"
            )


        # =============================================
        # VALIDATION AFTER FORM SUBMISSION
        # =============================================

        if submitted:

            if not confirmed:

                st.warning(
                    "Please confirm that you checked the "
                    "information against the original invoice."
                )

            else:

                try:

                    updated_items = []

                    for item in edited_items.to_dict("records"):

                        description = str(
                            item.get("description") or ""
                        ).strip()

                        if not description:
                            continue

                        quantity_value = item.get("quantity")

                        if (
                            quantity_value is None
                            or pd.isna(quantity_value)
                        ):
                            quantity = None
                        else:
                            quantity = float(quantity_value)

                        def clean_value(value):

                            if value is None or pd.isna(value):
                                return None

                            result = str(value).strip()

                            return result if result else None

                        updated_items.append(
                            LineItem(
                                description=description,
                                quantity=quantity,
                                unit_price=clean_value(
                                    item.get("unit_price")
                                ),
                                line_total=clean_value(
                                    item.get("line_total")
                                )
                            )
                        )

                    updated_invoice = Invoice(
                        vendor_name=vendor_name.strip() or None,
                        vendor_address=vendor_address.strip() or None,
                        invoice_number=invoice_number.strip() or None,
                        invoice_date=invoice_date.strip() or None,
                        due_date=due_date.strip() or None,
                        currency=currency.strip() or None,
                        line_items=updated_items,
                        subtotal=subtotal.strip() or None,
                        tax_amount=tax_amount.strip() or None,
                        total_amount=total_amount.strip() or None,
                        extraction_notes=[
                            note.strip()
                            for note in notes.splitlines()
                            if note.strip()
                        ]
                    )

                    # Run independent financial validation
                    validation = validate_invoice(updated_invoice)

                    # Check existing database records
                    duplicate = find_duplicate(updated_invoice)

                    final_status = validation["status"]

                    if duplicate:

                        if duplicate["type"] == "HIGH":

                            final_status = "BLOCK"

                        elif final_status == "PASS":

                            final_status = "REVIEW"

                    # Store results in session state
                    st.session_state.invoice = updated_invoice
                    st.session_state.validation = validation
                    st.session_state.duplicate = duplicate
                    st.session_state.final_status = final_status
                    st.session_state.validation_ready = True
                    st.session_state.saved_record_id = None

                except Exception as error:

                    st.error(
                        f"Validation failed: {error}"
                    )


        # =============================================
        # DISPLAY VALIDATION RESULTS
        # =============================================

        if st.session_state.validation_ready:

            validation = st.session_state.validation
            duplicate = st.session_state.duplicate
            final_status = st.session_state.final_status

            st.divider()

            st.subheader("Validation Results")

            if duplicate:

                st.warning(
                    f"{duplicate['type']} DUPLICATE: "
                    f"{duplicate['message']} "
                    f"Existing record ID: {duplicate['invoice_id']}"
                )

            if final_status == "BLOCK":

                st.error(
                    "BLOCK — Do not proceed with this invoice."
                )

            elif final_status == "REVIEW":

                st.warning(
                    "REVIEW — Human verification is required."
                )

            else:

                st.success(
                    "PASS — Automated checks passed."
                )

            st.markdown("### Validation Details")

            for check in validation["passed_checks"]:
                st.write(f"✅ {check}")

            for warning in validation["warnings"]:
                st.write(f"⚠️ {warning}")

            for issue in validation["issues"]:
                st.write(f"❌ {issue}")


            # =========================================
            # SAVE INVOICE
            # =========================================

            if final_status == "BLOCK":

                st.error(
                    "This invoice cannot be saved because "
                    "blocking issues or a confirmed duplicate "
                    "were detected."
                )

            elif st.session_state.saved_record_id is not None:

                st.success(
                    "Invoice already saved. Record ID: "
                    f"{st.session_state.saved_record_id}"
                )

            else:

                st.markdown("### Human Review")

                st.caption(
                    "Saving records that you have reviewed. "
                    "PASS does not mean payment is authorized."
                )

                if st.button(
                    "Save Reviewed Invoice",
                    type="primary"
                ):

                    # Check again immediately before saving
                    latest_duplicate = find_duplicate(
                        st.session_state.invoice
                    )

                    if latest_duplicate and latest_duplicate["type"] == "HIGH":

                        st.error(
                            "Duplicate detected. This invoice "
                            "was not saved."
                        )

                        st.session_state.duplicate = latest_duplicate
                        st.session_state.final_status = "BLOCK"

                    else:

                        record_id = save_invoice(
                            st.session_state.invoice,
                            reviewed=True
                        )

                        st.session_state.saved_record_id = record_id

                        st.success(
                            f"Invoice saved successfully! "
                            f"Record ID: {record_id}"
                        )


    # =================================================
    # SOURCE TEXT
    # =================================================

    if st.session_state.source_text:

        with st.expander("View Extracted Source Text"):

            st.text(st.session_state.source_text)


# =====================================================
# INVOICE HISTORY
# =====================================================

with history_tab:

    st.subheader("Previously Processed Invoices")

    records = get_all_invoices()

    if records:

        history_data = []

        for record in records:

            history_data.append({

                "ID": record["id"],

                "Vendor": record["vendor_name"],

                "Invoice Number": record["invoice_number"],

                "Date": record["invoice_date"],

                "Total": record["total_amount"],

                "Currency": record["currency"],

                "Human Reviewed": (
                    "Yes" if record["reviewed"] else "No"
                )

            })

        st.dataframe(
            pd.DataFrame(history_data),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Invoice records are stored in the local SQLite database."
        )

    else:

        st.info(
            "No invoices have been processed yet."
        )
