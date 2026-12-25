"""Classification cues. The local model is not called."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.extraction.evidence import build_field_evidence
from ai_engine.llm.document_cues import decide_document_type

CDC_MENTION = """CAHIER DES CHARGES
1.3 Synthese
Factures
formulaires et documents administratifs
contrats
Les entreprises recoivent quotidiennement des factures, des contrats, des formulaires et des documents administratifs
"""


def test_a_real_invoice_heading_stays_invoice() -> None:
    text = "INVOICE\nSupplier: ACME SA\nInvoice number: FAC-001\nInvoice date: 2026-12-05"
    final, note = decide_document_type("invoice", text)
    assert final == "invoice"
    assert note is None


def test_a_facture_mention_is_not_an_invoice() -> None:
    final, note = decide_document_type("invoice", CDC_MENTION)
    assert final == "unknown"
    assert note is not None
    assert "cahier des charges" in note
    assert "not as a bill heading" in note


def test_plural_factures_without_a_specification_title_is_not_an_invoice() -> None:
    final, note = decide_document_type(
        "invoice",
        "Documents concernes\nFactures\nContrats\nFormulaires",
    )
    assert final == "unknown"
    assert note is not None
    assert "not an invoice" in note


def test_contract_form_and_administrative_headings_agree_with_the_model() -> None:
    assert decide_document_type("contract", "CONTRACT\nContract title: Service Agreement")[0] == "contract"
    assert decide_document_type("form", "FORM\nForm type: Leave Request")[0] == "form"
    assert decide_document_type("administrative", "ADMINISTRATIVE DOCUMENT\nReference: ADM-7781")[0] == "administrative"


def test_a_specification_becomes_administrative_only_when_the_model_agrees() -> None:
    final, note = decide_document_type("administrative", "CAHIER DES CHARGES\nSommaire")
    assert final == "administrative"
    assert note is None


def test_contradictory_headings_are_unknown() -> None:
    final, note = decide_document_type("invoice", "INVOICE\nCONTRACT")
    assert final == "unknown"
    assert note is not None
    assert "more than one document heading" in note


def test_an_uncertain_label_without_a_heading_is_unknown() -> None:
    final, note = decide_document_type("contract", "Notes about the office kitchen.")
    assert final == "unknown"
    assert note is not None
    assert "no matching title" in note


def test_unknown_with_no_cues_is_not_changed_to_invoice() -> None:
    final, note = decide_document_type("unknown", "Notes about the office kitchen.")
    assert final == "unknown"
    assert note is None


def test_field_evidence_quotes_only_kept_values() -> None:
    text = "INVOICE\nSupplier: ACME SA\nTotal before tax: 10000"
    evidence = build_field_evidence(
        {"supplier": "ACME SA", "due_date": None, "total_before_tax": 10000},
        text,
    )
    assert "ACME SA" in evidence["supplier"]
    assert "10000" in evidence["total_before_tax"]
    assert "due_date" not in evidence
