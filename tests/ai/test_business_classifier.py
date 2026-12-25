"""Business classifier routing. The checkpoint is loaded. Qwen is not called."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.classification.business_classifier import (
    load_business_classifier,
    predict_business_type,
)
from ai_engine.classification.preprocess import clip, prepare_inference_text, strip_html
from ai_engine.llm.classifier import classify_document
from ai_engine.llm.document_cues import decide_document_type


class _FakeLLM:
    def __init__(self, document_type: str) -> None:
        self.document_type = document_type

    def complete_json(self, *_args, **_kwargs):
        return {"document_type": self.document_type}, '{"document_type":"%s"}' % self.document_type, []


INVOICE_OCR = (
    "INVOICE\nSupplier: ACME SA\nInvoice number: FAC-001\nInvoice date: 2026-12-05\n"
    "Total before tax: 10000\nTax amount: 2000\nTotal including tax: 12000\nCurrency: EUR"
)
FUNSD_LIKE = (
    "FACSIMILE TRANSMISSION COVER SHEET FAX NUMBER TO FROM DATE NUMBER OF PAGES "
    "CONFIDENTIAL ATTORNEY GENERAL OFFICE PLEASE PRINT NAME SIGNATURE DATE"
)
MEMO = (
    "PROJECT-GENERATED FIXTURE\nInternal memo\n"
    "This memo mentions factures, contrats and formulaires only as examples.\n"
    "It is not a bill."
)


def test_preprocess_matches_training_clip() -> None:
    raw = "  Hello\n\nWorld  "
    assert clip(raw) == "Hello World"
    html = "<p>Federal&nbsp;Register</p>"
    assert "Federal" in strip_html(html)
    prepared = prepare_inference_text("INVOICE\nSupplier: ACME SA")
    assert prepared == "INVOICE Supplier: ACME SA"
    assert len(prepare_inference_text("x" * 25000)) == 20000


def test_checkpoint_loads_once_and_does_not_know_invoice() -> None:
    first = load_business_classifier()
    second = load_business_classifier()
    assert first is second
    assert first["invoice_trained"] is False
    assert first["labels"] == ["contract", "form", "administrative"]
    assert first["unknown_threshold"] > 0.0
    scored = predict_business_type(INVOICE_OCR)
    assert scored["predicted"] in {"contract", "form", "administrative"}
    assert scored["label"] != "invoice"
    assert scored["invoice_trained"] is False


def test_invoice_pipeline_is_not_overwritten_by_the_three_class_model() -> None:
    final, _raw, _errors, qwen_label, details = classify_document(
        INVOICE_OCR, llm=_FakeLLM("invoice")
    )
    assert qwen_label == "invoice"
    assert final == "invoice"
    assert details["routing"] == "invoice_pipeline"
    assert details["displayed_category"] == "invoice"
    business = details["business_classifier"]
    assert business["predicted"] != "invoice"
    assert business["used_for_decision"] is False
    assert business["accepted"] is False
    assert final != "form"


def test_invoice_heading_keeps_invoice_when_qwen_returns_unknown() -> None:
    agreed, _note = decide_document_type("unknown", INVOICE_OCR)
    assert agreed == "invoice"
    final, _raw, _errors, _label, details = classify_document(
        INVOICE_OCR, llm=_FakeLLM("unknown")
    )
    assert final == "invoice"
    assert details["routing"] == "invoice_pipeline"
    assert details["displayed_category"] == "invoice"
    assert details["business_classifier"]["accepted"] is False


def test_mention_of_factures_stays_unknown() -> None:
    final, _raw, _errors, _label, details = classify_document(MEMO, llm=_FakeLLM("invoice"))
    assert final == "unknown"
    assert details["routing"] == "invoice_guard"
    assert details["displayed_category"] == "unknown"
    assert details["business_classifier"]["used_for_decision"] is False


def test_heading_agreement_keeps_qwen_contract() -> None:
    text = "CONTRACT\nContract title: Service Agreement\nParties: ACME SA"
    final, _raw, _errors, _label, details = classify_document(text, llm=_FakeLLM("contract"))
    assert final == "contract"
    assert details["routing"] == "qwen_rules_accepted"


def test_model_can_propose_form_when_qwen_rules_refuse() -> None:
    final, _raw, errors, _label, details = classify_document(
        FUNSD_LIKE, llm=_FakeLLM("unknown")
    )
    business = details["business_classifier"]
    if business.get("accepted") and business.get("label") == "form":
        assert final == "form"
        assert details["routing"] == "business_classifier"
        assert details["displayed_category"] == "form"
        assert details["business_classifier"]["used_for_decision"] is True
    else:
        assert final == "unknown"
        assert details["routing"] == "unknown_refusal"
        assert details["displayed_category"] == "unknown"
        assert any("unknown" in item for item in errors)


def test_short_text_is_out_of_distribution() -> None:
    scored = predict_business_type("too short")
    assert scored["accepted"] is False
    assert scored["label"] == "unknown"
    assert scored["ood"] is True
