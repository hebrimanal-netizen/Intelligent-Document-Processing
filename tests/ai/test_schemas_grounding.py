"""Unit tests for schemas and grounding. The LLM is not called."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from ai_engine.cleaning.validation_service import (
    clean_administrative,
    clean_contract,
    clean_form,
)
from ai_engine.extraction.schemas import empty_extracted_data, normalize_document_type
from ai_engine.pipeline import decide_processing_status, process_document
from assert_grounded import assert_values_grounded
from writable_tmp import writable_test_dir


CONTRACT_OCR = "\n".join(
    [
        "Contract title: Service Agreement",
        "Parties: ACME SA",
        "Parties: Northwind Ltd",
        "Contract reference: CTR-2026-14",
        "Start date: 2026-01-01",
        "End date: 2026-12-31",
        "Either party may end the agreement with thirty days notice.",
    ]
)

FORM_OCR = "\n".join(
    [
        "Form type: Leave Request",
        "Employee name",
        "Ada Lovelace",
        "Department",
        "Research",
        "Submit this form before the leave starts.",
    ]
)


def test_exact_labels_only() -> None:
    assert normalize_document_type(" Invoice ") == "invoice"
    assert normalize_document_type("receipt") is None
    assert normalize_document_type("administrative document") is None
    assert empty_extracted_data("unknown") == {}
    assert empty_extracted_data("invoice")["due_date"] is None


def test_contract_drops_ungrounded_party_and_paraphrase() -> None:
    cleaned, errors = clean_contract(
        {
            "contract_title": "Service Agreement",
            "parties": ["ACME SA", "Ghost LLC"],
            "contract_reference": "CTR-2026-14",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "important_information": "ACME SA may terminate whenever it wants.",
        },
        CONTRACT_OCR,
    )
    assert cleaned["contract_title"] == "Service Agreement"
    assert cleaned["parties"] == ["ACME SA"]
    assert cleaned["important_information"] == "Either party may end the agreement with thirty days notice."
    assert cleaned["important_information"] != "ACME SA may terminate whenever it wants."
    assert any("Ghost LLC" in error for error in errors)
    assert any("important_information" in error for error in errors)


def test_form_does_not_invent_a_value_for_a_name() -> None:
    cleaned, errors = clean_form(
        {
            "form_type": "Leave Request",
            "field_names": ["Employee name", "Ghost"],
            "field_values": ["Invented Person", "Nope", "extra"],
            "important_information": "Submit this form before the leave starts.",
        },
        FORM_OCR,
    )
    assert cleaned["form_type"] == "Leave Request"
    assert cleaned["field_names"] == ["Employee name"]
    assert cleaned["field_values"] == [None]
    assert cleaned["important_information"] == "Submit this form before the leave starts."
    assert any("extra field_values" in error for error in errors)
    assert any("Invented Person" in error for error in errors)


STORED_CONTRACT_OCR = (
    "PROJECT-GENERATED FIXTURE\nNOT A PUBLIC DATASET\nCONTRACT\n"
    "Contract title: Service Agreement\nParties: ACME SA\nParties: Northwind Ltd\n"
    "Contract reference: CTR-2026-14\nStart date: 2026-01-01\nEnd date: 2026-12-31\n"
    "thirty\ndays notice:\nEither party may end the agreement with"
)
STORED_FORM_OCR = (
    "PROJECT-GENERATED FIXTURE\nNOT A PUBLIC DATASET\nFORM\n"
    "Form type: Leave Request\nField name: Employee name\nField value: Ada Lovelace\n"
    "Field name: Department\nField value: Research\n"
    "Submit this form before the leave starts_"
)


def test_contract_keeps_important_information_when_ocr_reorders_the_line() -> None:
    cleaned, errors = clean_contract(
        {
            "contract_title": "Service Agreement",
            "parties": ["ACME SA", "Northwind Ltd"],
            "contract_reference": "CTR-2026-14",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "important_information": "Either party may end the agreement with thirty days notice.",
        },
        STORED_CONTRACT_OCR,
    )
    assert cleaned["important_information"] == (
        "Either party may end the agreement with thirty days notice."
    )
    assert not any("important_information" in error for error in errors)


def test_contract_still_drops_a_paraphrase_on_the_stored_ocr() -> None:
    cleaned, errors = clean_contract(
        {
            "contract_title": "Service Agreement",
            "parties": ["ACME SA", "Northwind Ltd"],
            "contract_reference": "CTR-2026-14",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "important_information": "ACME SA may terminate whenever it wants.",
        },
        STORED_CONTRACT_OCR,
    )
    assert cleaned["important_information"] != "ACME SA may terminate whenever it wants."
    assert cleaned["important_information"] == (
        "thirty days notice: Either party may end the agreement with"
    )
    assert any("important_information" in error for error in errors)


def test_form_keeps_important_information_when_ocr_changes_the_final_stop() -> None:
    cleaned, _errors = clean_form(
        {
            "form_type": "Leave Request",
            "field_names": ["Employee name", "Department"],
            "field_values": ["Ada Lovelace", "Research"],
            "important_information": "Submit this form before the leave starts.",
        },
        STORED_FORM_OCR,
    )
    assert cleaned["important_information"] == "Submit this form before the leave starts."
    assert cleaned["field_values"] == ["Ada Lovelace", "Research"]


def test_administrative_keeps_grounded_important_information() -> None:
    cleaned, errors = clean_administrative(
        {
            "document_category": "Residence Certificate",
            "reference": "ADM-7781",
            "date": "2026-03-15",
            "issuing_organization": "City Hall",
            "important_information": "This certificate confirms the registered address.",
        },
        "Document category: Residence Certificate\nReference: ADM-7781\n"
        "Date: 2026-03-15\nIssuing organization: City Hall\n"
        "This certificate confirms the registered address.",
    )
    assert cleaned["important_information"] == "This certificate confirms the registered address."
    assert cleaned["reference"] == "ADM-7781"
    assert not any("important_information" in error for error in errors)


def test_administrative_does_not_complete_with_split_header_fragments() -> None:
    cleaned, errors = clean_administrative(
        {
            "document_category": "Residence Certificate",
            "reference": "ADM-7781",
            "date": "2026-03-15",
            "issuing_organization": "City Hall",
            "important_information": "This certificate confirms the registered address:",
        },
        "PROJECT-GENERATED FIXTURE\nNOT A\nPUBLIC DATASET\nADMINISTRATIVE DOCUMENT\n"
        "Document category: Residence Certificate\nReference: ADM-7781\n"
        "Date: 2026-03-15\nIssuing organization: City Hall\n"
        "This certificate confirms the registered address:",
    )
    important = cleaned["important_information"] or ""
    assert "NOT A" not in important
    assert "PUBLIC DATASET" not in important
    assert "registered address" in important
    assert not any("Completed important_information" in error for error in errors)


def test_contract_completes_a_fragment_from_reordered_ocr() -> None:
    cleaned, errors = clean_contract(
        {
            "contract_title": "Service Agreement",
            "parties": ["ACME SA", "Northwind Ltd"],
            "contract_reference": "CTR-2026-14",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "important_information": "thirty days notice:",
        },
        STORED_CONTRACT_OCR,
    )
    assert cleaned["important_information"] == (
        "thirty days notice: Either party may end the agreement with"
    )
    assert "Either" in cleaned["important_information"]
    assert any("Completed important_information" in error for error in errors)


def test_form_recovers_null_important_information_from_ocr() -> None:
    cleaned, errors = clean_form(
        {
            "form_type": "Leave Request",
            "field_names": ["Employee name", "Department"],
            "field_values": ["Ada Lovelace", "Research"],
            "important_information": None,
        },
        STORED_FORM_OCR,
    )
    assert cleaned["important_information"] == "Submit this form before the leave starts"
    assert any("Recovered important_information" in error for error in errors)


def test_administrative_keeps_ocr_date_when_model_returns_iso() -> None:
    cleaned, errors = clean_administrative(
        {
            "document_category": None,
            "reference": None,
            "date": "2026-12-01",
            "issuing_organization": None,
            "important_information": None,
        },
        "AGENCY: Small Business Administration.\nACTION: Notice\n"
        "dated December 1, 2026\nIssued on December 1, 2026.",
    )
    assert cleaned["date"] == "December 1, 2026"
    assert cleaned["document_category"] == "Notice"
    assert cleaned["issuing_organization"] == "Small Business Administration"
    assert any("date" in error for error in errors)


def test_noisy_contract_recovers_ocr_title_without_correcting_spelling() -> None:
    ocr = (
        "This Bosiness ALfiliate Agreement dated Jamcary 28, 2095 "
        "between George D. Green and UNION DENTAL CORP, a Florida corporation. "
        "Representation and Warranty"
    )
    cleaned, errors = clean_contract(
        {
            "contract_title": "Business Affiliate Agreement",
            "parties": None,
            "contract_reference": None,
            "start_date": None,
            "end_date": None,
            "important_information": None,
        },
        ocr,
    )
    assert cleaned["contract_title"] == "Bosiness ALfiliate Agreement"
    assert cleaned["parties"] == ["George D. Green", "UNION DENTAL CORP"]
    assert "Business Affiliate Agreement" != cleaned["contract_title"]
    assert any("contract_title" in error for error in errors)


def test_administrative_does_not_complete_with_a_wrapped_banner() -> None:
    ocr = (
        "PROJECT-GENERATED FIXTURE\nNOT A\nPUBLIC DATASET\nADMINISTRATIVE DOCUMENT\n"
        "Document category: Residence Certificate\nReference: ADM-7781\n"
        "Date: 2026-03-15\nIssuing organization: City Hall\n"
        "This certificate confirms the registered address:"
    )
    cleaned, errors = clean_administrative(
        {
            "document_category": "Residence Certificate",
            "reference": "ADM-7781",
            "date": "2026-03-15",
            "issuing_organization": "City Hall",
            "important_information": "This certificate confirms the registered address:",
        },
        ocr,
    )
    assert cleaned["important_information"] == "This certificate confirms the registered address."
    assert "NOT A PUBLIC DATASET" not in (cleaned["important_information"] or "")
    assert not any("Completed important_information" in error for error in errors)


def test_contract_drops_an_apostrophe_absent_from_ocr() -> None:
    cleaned, errors = clean_contract(
        {
            "contract_title": "Service Agreement",
            "parties": ["ACME SA", "Northwind Ltd"],
            "contract_reference": "CTR-2026-14",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "important_information": "Either party may end the agreement with thirty days' notice.",
        },
        STORED_CONTRACT_OCR,
    )
    assert cleaned["important_information"] == "Either party may end the agreement with thirty days notice."
    assert any("apostrophe" in error for error in errors)


def test_form_restores_a_stop_when_ocr_ends_with_underscore() -> None:
    cleaned, errors = clean_form(
        {
            "form_type": "Leave Request",
            "field_names": ["Employee name", "Department"],
            "field_values": ["Ada Lovelace", "Research"],
            "important_information": "Submit this form before the leave starts_",
        },
        STORED_FORM_OCR,
    )
    assert cleaned["important_information"] == "Submit this form before the leave starts."
    assert any("final stop" in error for error in errors)


def test_administrative_nulls_a_missing_reference() -> None:
    cleaned, _errors = clean_administrative(
        {
            "document_category": "Residence Certificate",
            "reference": "ADM-0000",
            "date": "2026-03-15",
            "issuing_organization": "City Hall",
            "important_information": None,
        },
        "Document category: Residence Certificate\nDate: 2026-03-15\nIssuing organization: City Hall",
    )
    assert cleaned["document_category"] == "Residence Certificate"
    assert cleaned["reference"] is None
    assert cleaned["date"] == "2026-03-15"
    assert cleaned["issuing_organization"] == "City Hall"


def test_processing_status_is_partial_when_document_ai_does_not_run() -> None:
    assert (
        decide_processing_status(
            has_ocr_text=True,
            document_ai_status="not_run",
            pipeline_failed=False,
            has_quality_errors=False,
        )
        == "partial"
    )
    assert (
        decide_processing_status(
            has_ocr_text=False,
            document_ai_status="not_run",
            pipeline_failed=False,
            has_quality_errors=False,
        )
        == "failed"
    )
    assert (
        decide_processing_status(
            has_ocr_text=True,
            document_ai_status="completed",
            pipeline_failed=False,
            has_quality_errors=False,
        )
        == "processed"
    )


def test_invalid_document_type_does_not_call_the_invoice_schema(tmp_path: Path) -> None:
    result = process_document(str(tmp_path / "missing.pdf"), document_type="receipt")
    assert result["processing_status"] == "failed"
    assert result["document_type"] == "unknown"
    assert result["extracted_data"] == {}
    assert result["document_analysis"]["status"] == "not_run"
    assert result["document_analysis"]["layoutlm"]["executed"] is False
    assert result["ocr"]["engine"] is None


def test_missing_document_fails_without_invented_text() -> None:
    missing = Path(r"F:\Intelligent-Document-Processing\tests\ai\fixtures\does_not_exist.pdf")
    assert not missing.exists()
    result = process_document(str(missing))
    assert result["processing_status"] == "failed"
    assert result["document_type"] == "unknown"
    assert result["extracted_text"] == ""
    assert result["extracted_data"] == {}
    assert result["ocr"]["full_text"] == ""
    assert any("Document not found" in item for item in result["errors"])


def test_unknown_ocr_engine_fails_without_invented_text() -> None:
    missing = Path(r"F:\Intelligent-Document-Processing\tests\ai\fixtures\does_not_exist.pdf")
    result = process_document(str(missing), document_type="invoice", ocr_engine="cloudocr")
    assert result["processing_status"] == "failed"
    assert result["extracted_text"] == ""
    assert result["ocr"]["engine"] is None
    assert any("OCR engine" in item for item in result["errors"])
    assert all(value is None for value in result["extracted_data"].values())


def test_unsupported_suffix_fails_without_invented_text() -> None:
    invalid = writable_test_dir() / "idp_invalid_suffix_2026-12-20.txt"
    invalid.write_text("not a document", encoding="utf-8")
    result = process_document(str(invalid), document_type="invoice")
    assert result["processing_status"] == "failed"
    assert result["document_type"] == "invoice"
    assert result["extracted_text"] == ""
    assert all(value is None for value in result["extracted_data"].values())
    assert any("Unsupported file type" in item for item in result["errors"])
    assert result["ocr"]["engine"] is None


def test_grounding_accepts_a_sentence_when_ocr_reorders_the_words() -> None:
    ocr = "days notice:\nthirty\nEither party may end the agreement with"
    assert_values_grounded(
        "Either party may end the agreement with thirty days notice.",
        ocr,
        field="important_information",
    )


def test_grounding_rejects_a_word_absent_from_ocr() -> None:
    ocr = "days notice:\nthirty\nEither party may end the agreement with"
    try:
        assert_values_grounded("Either party may terminate whenever it wants.", ocr)
    except AssertionError:
        return
    raise AssertionError("invented words must stay ungrounded")


def test_missing_invoice_keeps_null_fields() -> None:
    missing = Path(r"F:\Intelligent-Document-Processing\tests\ai\fixtures\does_not_exist.pdf")
    result = process_document(str(missing), document_type="invoice")
    assert result["processing_status"] == "failed"
    assert result["document_type"] == "invoice"
    assert result["extracted_text"] == ""
    assert result["extracted_data"]["supplier"] is None
    assert result["extracted_data"]["invoice_number"] is None
    assert all(value is None for value in result["extracted_data"].values())
