"""Title, heading, and vocabulary cues. A single mention is not a document type."""

from __future__ import annotations

import re

_LEADING_WORD = re.compile(r"[A-Za-zÀ-ÿ]+")
_SPEC_LINE = re.compile(r"(?i)^cahier\s+des\s+charges\b")
_PLURAL_INVOICE = re.compile(r"(?i)(?<![a-z])(factures|invoices)(?![a-z])")
_VOCABULARY = re.compile(
    r"(?i)(?<![a-z])(factures?|invoices?|contrats?|formulaires?|administratifs?|"
    r"cahier\s+des\s+charges)(?![a-z])"
)

_TITLE_WORDS = {
    "invoice": frozenset({"invoice", "facture"}),
    "contract": frozenset({"contract", "contrat", "agreement"}),
    "form": frozenset({"form", "formulaire"}),
    "administrative": frozenset({"administrative", "administratif"}),
}


def collect_document_cues(ocr_text: str) -> dict:
    """Read headings from the whole OCR text. Plurals are mentions, not titles."""
    lines = [line.strip() for line in (ocr_text or "").splitlines() if line.strip()]
    headings = []
    specification = False
    for line in lines:
        if _SPEC_LINE.search(line):
            specification = True
        label = _title_label(line)
        if label and label not in headings:
            headings.append(label)
    invoice_heading = "invoice" in headings
    return {
        "headings": headings,
        "specification": specification,
        "invoice_heading": invoice_heading,
        "invoice_mention_only": bool(_PLURAL_INVOICE.search(ocr_text or "")) and not invoice_heading,
    }


def decide_document_type(model_label: str | None, ocr_text: str) -> tuple[str, str | None]:
    """Accept a model label only when the cues agree. Uncertainty stays unknown.

    Invoice is accepted only with an invoice or facture heading. A cahier des
    charges that merely lists factures is not an invoice. A contradictory
    heading and model label becomes unknown. Unknown is never replaced by invoice
    unless the OCR text itself has an invoice heading.
    """
    label = model_label if model_label in {"invoice", "contract", "form", "administrative", "unknown"} else "unknown"
    cues = collect_document_cues(ocr_text)
    headings = list(cues["headings"])
    if cues["specification"] and "invoice" in headings:
        return (
            "unknown",
            "The text has both an invoice heading and a cahier des charges title. "
            "document_type was set to unknown.",
        )
    if len(headings) > 1:
        return (
            "unknown",
            "The text has more than one document heading. document_type was set to unknown.",
        )
    if cues["specification"] and not headings:
        if label == "administrative":
            return "administrative", None
        if label == "invoice":
            return (
                "unknown",
                "The model returned invoice. The OCR title is a cahier des charges, and factures "
                "are mentioned as a document type, not as a bill heading. document_type was set to unknown.",
            )
        return (
            "unknown",
            "The OCR title is a cahier des charges. The model label was not administrative. "
            "document_type was set to unknown.",
        )
    if len(headings) == 1:
        chosen = headings[0]
        if label == chosen:
            return chosen, None
        if label == "unknown":
            return (
                chosen,
                f"The model returned unknown. The OCR heading supports {chosen}. The heading was kept.",
            )
        return (
            "unknown",
            f"The model returned {label}, which contradicts the OCR heading {chosen}. "
            "document_type was set to unknown.",
        )
    if label == "invoice" or cues["invoice_mention_only"]:
        return (
            "unknown",
            "There is no invoice heading. A mention of factures or invoices is not an invoice. "
            "document_type was set to unknown.",
        )
    if label in {"contract", "form", "administrative"}:
        return (
            "unknown",
            f"The model returned {label}, but no matching title or heading was found. "
            "document_type was set to unknown.",
        )
    return "unknown", None


def build_classification_brief(page_texts: list[str], max_chars: int) -> tuple[str, bool]:
    """Build one bounded prompt from every page. Identical excerpts are kept once."""
    parts = [
        "Use the title, the headings, and the vocabulary together.",
        "A mention of factures, invoices, contrats, formulaires, or administrative documents in a list is not an invoice.",
        "A cahier des charges is not an invoice.",
        "If the cues disagree or are thin, the label is unknown.",
    ]
    seen: set[str] = set()
    snippets = 0
    for index, page in enumerate(page_texts, start=1):
        lines = [line.strip() for line in (page or "").splitlines() if line.strip()]
        if not lines:
            continue
        if index == 1:
            _add_part(parts, seen, f"Page {index} opening:\n" + "\n".join(lines[:12]))
        heading_lines = [line for line in lines if _title_label(line) or _SPEC_LINE.search(line)]
        if heading_lines and index != 1:
            _add_part(parts, seen, f"Page {index} headings:\n" + "\n".join(heading_lines[:8]))
        for match in _VOCABULARY.finditer(page or ""):
            if snippets >= 8:
                break
            start = max(0, match.start() - 80)
            end = min(len(page), match.end() + 80)
            snippet = re.sub(r"\s+", " ", page[start:end]).strip()
            if _add_part(parts, seen, f"Page {index} vocabulary: {snippet}"):
                snippets += 1
    text = "\n\n".join(parts).strip()
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars], True


def _add_part(parts: list[str], seen: set[str], block: str) -> bool:
    if block in seen:
        return False
    seen.add(block)
    parts.append(block)
    return True


def _title_label(line: str) -> str | None:
    match = _LEADING_WORD.match(line.strip())
    if not match:
        return None
    word = match.group(0).lower()
    rest_index = match.end()
    remainder = line.strip()[rest_index:].strip()
    if remainder and len(line.strip()) > 80:
        return None
    for label, words in _TITLE_WORDS.items():
        if word in words:
            return label
    return None
