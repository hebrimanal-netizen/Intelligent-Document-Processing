"""Drop values that are not supported by the OCR text, then validate the schema."""

from __future__ import annotations

import re
from typing import Any

from pydantic import ValidationError

from ai_engine.cleaning.data_cleaner import (
    blank_to_none,
    compact_alnum,
    json_amount,
    numbers_in_text,
    parse_amount,
)
from ai_engine.cleaning.ocr_quality import assess_ocr_quality, value_looks_noisy
from ai_engine.extraction.schemas import (
    ADMINISTRATIVE_FIELDS,
    CONTRACT_FIELDS,
    FORM_FIELDS,
    INVOICE_FIELDS,
    AdministrativeData,
    ContractData,
    FormData,
    InvoiceData,
    empty_administrative,
    empty_contract,
    empty_form,
    empty_invoice,
)

STRING_FIELDS = ("supplier", "invoice_number", "invoice_date", "due_date", "currency")
AMOUNT_FIELDS = ("total_before_tax", "tax_amount", "total_including_tax")


def clean_invoice(raw: dict | None, ocr_text: str) -> tuple[dict, list[str]]:
    errors: list[str] = []
    source = raw or {}
    grounded: dict[str, Any] = {}
    for field in STRING_FIELDS:
        grounded[field] = _ground_string(field, source.get(field), ocr_text, errors)
    for field in AMOUNT_FIELDS:
        grounded[field] = _ground_amount(field, source.get(field), ocr_text, errors)
    try:
        validated = InvoiceData.model_validate(grounded).model_dump()
    except ValidationError as exc:
        errors.append(f"Invoice JSON failed schema validation: {exc}")
        return empty_invoice(), errors
    return {field: validated[field] for field in INVOICE_FIELDS}, errors


_MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}
_MONTH_NAMES = {number: name.title() for name, number in _MONTHS.items()}
_WRITTEN_DATE = re.compile(
    r"\b("
    + "|".join(_MONTHS)
    + r")\s+(\d{1,2}),?\s+(\d{4})\b",
    re.IGNORECASE,
)
_ISO_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_TITLE_TAIL = re.compile(r"\b(agreement|contract|accord)\b", re.IGNORECASE)
_BETWEEN_PARTIES = re.compile(
    r"\bbetween\s+(.+?)\s+and\s+(.+?)(?:\s*\(|,|\.|$)",
    re.IGNORECASE,
)


def _collapsed(text: str) -> str:
    return " ".join(str(text or "").split())


def _parse_calendar_date(value: str) -> tuple[int, int, int] | None:
    text = str(value or "").strip()
    iso = _ISO_DATE.fullmatch(text)
    if iso:
        year, month, day = (int(iso.group(1)), int(iso.group(2)), int(iso.group(3)))
        if 1 <= month <= 12 and 1 <= day <= 31:
            return year, month, day
        return None
    written = _WRITTEN_DATE.fullmatch(text)
    if written:
        month = _MONTHS[written.group(1).casefold()]
        day = int(written.group(2))
        year = int(written.group(3))
        if 1 <= day <= 31:
            return year, month, day
    return None


def _ocr_date_span(calendar: tuple[int, int, int], ocr_text: str) -> str | None:
    year, month, day = calendar
    iso = f"{year:04d}-{month:02d}-{day:02d}"
    if _string_present(iso, ocr_text):
        return iso
    collapsed = _collapsed(ocr_text)
    month_name = _MONTH_NAMES[month]
    candidates = [
        f"{month_name} {day}, {year}",
        f"{month_name} {day} {year}",
        f"{day} {month_name} {year}",
        f"{month:02d}/{day:02d}/{year}",
        f"{month}/{day}/{year}",
    ]
    for candidate in candidates:
        if _string_present(candidate, ocr_text) or _string_present(candidate, collapsed):
            match = re.search(re.escape(candidate), collapsed, flags=re.IGNORECASE)
            return match.group(0) if match else candidate
    return None


def _ground_date(field: str, value: Any, ocr_text: str, errors: list[str]) -> str | None:
    grounded = _ground_string(field, value, ocr_text, errors)
    if grounded is not None:
        return grounded
    value = blank_to_none(value)
    if value is None:
        return None
    calendar = _parse_calendar_date(str(value).strip())
    if calendar is None:
        return None
    span = _ocr_date_span(calendar, ocr_text)
    if span is None:
        return None
    errors.append(f"Kept {field} as the OCR date span {span!r}.")
    return span


def _recover_contract_title(current: str | None, ocr_text: str, errors: list[str]) -> str | None:
    if current and _TITLE_TAIL.search(current):
        return current
    collapsed = _collapsed(ocr_text)
    match = re.search(
        r"\b([A-Z][A-Za-z0-9'*.-]+(?:\s+[A-Za-z0-9'*.-]+){0,5}\s+(?:Agreement|Contract|Accord))\b",
        collapsed,
    )
    if not match:
        return current
    span = match.group(1).strip()
    tokens = span.split()
    while tokens and tokens[0].casefold() in {"this", "the", "a", "an"}:
        tokens = tokens[1:]
    span = " ".join(tokens)
    if not span or not (_string_present(span, ocr_text) or _string_present(span, collapsed)):
        return current
    if current != span:
        errors.append(f"Recovered contract_title from OCR span {span!r}.")
    return span


def _recover_contract_parties(current: list[str] | None, ocr_text: str, errors: list[str]) -> list[str] | None:
    if current:
        return current
    collapsed = _collapsed(ocr_text)
    match = _BETWEEN_PARTIES.search(collapsed)
    if not match:
        return current
    kept: list[str] = []
    for raw in match.groups():
        name = re.sub(r"\s+", " ", raw).strip(" ,;:\"'")
        grounded = _ground_string("parties", name, ocr_text, errors)
        if grounded and grounded not in kept:
            kept.append(grounded)
    if kept:
        errors.append("Recovered parties from an OCR between/and span.")
        return kept
    return current


def _recover_labeled_value(
    current: str | None,
    ocr_text: str,
    labels: tuple[str, ...],
    field: str,
    errors: list[str],
) -> str | None:
    if current:
        return current
    collapsed = _collapsed(ocr_text)
    for label in labels:
        match = re.search(
            rf"\b{re.escape(label)}\s*:\s*(.+?)(?:\s+(?:AGENCY|ACTION|SUMMARY|DATE|REFERENCE)\s*:|$)",
            collapsed,
            flags=re.IGNORECASE,
        )
        if not match:
            continue
        value = match.group(1).strip(" .;")
        if field == "document_category":
            kept = []
            for token in value.split():
                if token.casefold().rstrip(".,") in {"dated", "issued", "summary", "incident"}:
                    break
                kept.append(token)
                if len(kept) >= 6:
                    break
            value = " ".join(kept)
        grounded = _ground_string(field, value, ocr_text, errors) or _ground_string(field, value, collapsed, errors)
        if grounded:
            errors.append(f"Recovered {field} from OCR label {label}.")
            return grounded
    return current


def _recover_administrative_date(current: str | None, ocr_text: str, errors: list[str]) -> str | None:
    if current:
        return current
    collapsed = _collapsed(ocr_text)
    match = re.search(
        r"\b(?:Issued on|dated)\s+(" + "|".join(_MONTH_NAMES.values()) + r")\s+(\d{1,2}),?\s+(\d{4})",
        collapsed,
        flags=re.IGNORECASE,
    )
    if not match:
        return current
    span = f"{match.group(1)} {match.group(2)}, {match.group(3)}"
    if not _string_present(span, collapsed) and not _string_present(
        f"{match.group(1)} {match.group(2)} {match.group(3)}", collapsed
    ):
        span = f"{match.group(1)} {match.group(2)} {match.group(3)}"
    grounded = _ground_string("date", span, ocr_text, errors) or _ground_string("date", span, collapsed, errors)
    if grounded:
        errors.append(f"Recovered date from OCR span {grounded!r}.")
        return grounded
    return current


def _ground_string(field: str, value: Any, ocr_text: str, errors: list[str]) -> str | None:
    value = blank_to_none(value)
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    if _string_present(text, ocr_text):
        return text
    errors.append(f"Discarded {field} because {text!r} is not present in the OCR text.")
    return None


def _alnum_runs(text: str) -> list[str]:
    return re.findall(r"[0-9a-z]+", text.casefold())


def _string_present(text: str, ocr_text: str) -> bool:
    """Keep a value only when its alphanumeric runs appear as OCR tokens.

    A substring of a longer token is not enough. EU is not kept from EUR.
    FAC-001 stays grounded when OCR wrote FAC-001 or FAC 001.
    """
    if not text or not ocr_text:
        return False
    bounded = r"(?<![0-9A-Za-z])" + re.escape(text) + r"(?![0-9A-Za-z])"
    if re.search(bounded, ocr_text):
        return True
    collapsed_text = " ".join(text.split())
    collapsed_ocr = " ".join(ocr_text.split())
    bounded_collapsed = r"(?<![0-9A-Za-z])" + re.escape(collapsed_text) + r"(?![0-9A-Za-z])"
    if collapsed_text and re.search(bounded_collapsed, collapsed_ocr):
        return True
    value_runs = _alnum_runs(text)
    ocr_runs = _alnum_runs(ocr_text)
    if not value_runs or not ocr_runs:
        return False
    width = len(value_runs)
    for index in range(0, len(ocr_runs) - width + 1):
        if ocr_runs[index : index + width] == value_runs:
            return True
    return False


def _ground_amount(field: str, value: Any, ocr_text: str, errors: list[str]) -> int | float | None:
    value = blank_to_none(value)
    if value is None:
        return None
    amount = parse_amount(value)
    if amount is None:
        errors.append(f"Discarded {field} because {value!r} is not a number present in the OCR text.")
        return None
    for candidate in numbers_in_text(ocr_text):
        if abs(candidate - amount) < 0.001:
            return json_amount(amount)
    errors.append(f"Discarded {field} because {amount} is not present in the OCR text.")
    return None


def clean_contract(raw: dict | None, ocr_text: str) -> tuple[dict, list[str]]:
    errors: list[str] = []
    source = raw or {}
    grounded = {
        "contract_title": _ground_string("contract_title", source.get("contract_title"), ocr_text, errors),
        "parties": _ground_parties(source.get("parties"), ocr_text, errors),
        "contract_reference": _ground_string("contract_reference", source.get("contract_reference"), ocr_text, errors),
        "start_date": _ground_date("start_date", source.get("start_date"), ocr_text, errors),
        "end_date": _ground_date("end_date", source.get("end_date"), ocr_text, errors),
        "important_information": _ground_important(source.get("important_information"), ocr_text, errors),
    }
    quality = assess_ocr_quality(ocr_text)
    if quality["too_noisy"]:
        errors.append(
            "OCR text is too noisy for reliable contract recovery. "
            "Noisy values were set to null. Remaining values must be verified."
        )
    else:
        grounded["contract_title"] = _recover_contract_title(grounded["contract_title"], ocr_text, errors)
        grounded["parties"] = _recover_contract_parties(grounded["parties"], ocr_text, errors)
        grounded["important_information"] = _recover_important(
            grounded["important_information"],
            ocr_text,
            [
                grounded["contract_title"],
                *(grounded["parties"] or []),
                grounded["contract_reference"],
                grounded["start_date"],
                grounded["end_date"],
            ],
            errors,
        )
        grounded["important_information"] = _align_important_to_ocr(
            grounded["important_information"], ocr_text, errors
        )
    grounded = _drop_unreliable_fields(grounded, quality, errors, drop_prose_when_noisy=True)
    return _validate(ContractData, grounded, CONTRACT_FIELDS, empty_contract, errors)


def clean_form(raw: dict | None, ocr_text: str) -> tuple[dict, list[str]]:
    errors: list[str] = []
    source = raw or {}
    names, values = _ground_form_fields(source.get("field_names"), source.get("field_values"), ocr_text, errors)
    grounded = {
        "form_type": _ground_string("form_type", source.get("form_type"), ocr_text, errors),
        "field_names": names,
        "field_values": values,
        "important_information": _ground_important(source.get("important_information"), ocr_text, errors),
    }
    quality = assess_ocr_quality(ocr_text)
    if quality["too_noisy"]:
        errors.append(
            "OCR text is too noisy for reliable form recovery. "
            "Noisy values were set to null. Remaining values must be verified."
        )
    else:
        used = [grounded["form_type"], *(names or []), *(values or [])]
        grounded["important_information"] = _recover_important(
            grounded["important_information"], ocr_text, used, errors
        )
        grounded["important_information"] = _align_important_to_ocr(
            grounded["important_information"], ocr_text, errors
        )
    grounded = _drop_unreliable_fields(grounded, quality, errors, drop_prose_when_noisy=True)
    return _validate(FormData, grounded, FORM_FIELDS, empty_form, errors)


def clean_administrative(raw: dict | None, ocr_text: str) -> tuple[dict, list[str]]:
    errors: list[str] = []
    source = raw or {}
    grounded = {
        "document_category": _ground_string("document_category", source.get("document_category"), ocr_text, errors),
        "reference": _ground_string("reference", source.get("reference"), ocr_text, errors),
        "date": _ground_date("date", source.get("date"), ocr_text, errors),
        "issuing_organization": _ground_string(
            "issuing_organization", source.get("issuing_organization"), ocr_text, errors
        ),
        "important_information": _ground_important(source.get("important_information"), ocr_text, errors),
    }
    quality = assess_ocr_quality(ocr_text)
    if quality["too_noisy"]:
        errors.append(
            "OCR text is too noisy for reliable administrative recovery. "
            "Noisy values were set to null. Remaining values must be verified."
        )
    else:
        grounded["document_category"] = _recover_labeled_value(
            grounded["document_category"], ocr_text, ("ACTION",), "document_category", errors
        )
        grounded["issuing_organization"] = _recover_labeled_value(
            grounded["issuing_organization"], ocr_text, ("AGENCY",), "issuing_organization", errors
        )
        grounded["date"] = _recover_administrative_date(grounded["date"], ocr_text, errors)
        grounded["important_information"] = _recover_important(
            grounded["important_information"],
            ocr_text,
            [
                grounded["document_category"],
                grounded["reference"],
                grounded["date"],
                grounded["issuing_organization"],
            ],
            errors,
        )
        grounded["important_information"] = _align_important_to_ocr(
            grounded["important_information"], ocr_text, errors
        )
    grounded = _drop_unreliable_fields(grounded, quality, errors, drop_prose_when_noisy=True)
    return _validate(AdministrativeData, grounded, ADMINISTRATIVE_FIELDS, empty_administrative, errors)


def _drop_unreliable_fields(
    grounded: dict,
    quality: dict,
    errors: list[str],
    *,
    drop_prose_when_noisy: bool,
) -> dict:
    cleaned = dict(grounded)
    for field, value in list(cleaned.items()):
        if value is None:
            continue
        if value_looks_noisy(value):
            cleaned[field] = None
            errors.append(f"Set {field} to null because the grounded value looks like noisy OCR.")
            continue
        if drop_prose_when_noisy and quality.get("too_noisy") and field == "important_information":
            cleaned[field] = None
            errors.append(
                "Set important_information to null because the OCR text is too noisy to treat prose as reliable."
            )
    return cleaned


def _validate(model: type, grounded: dict, fields: tuple[str, ...], empty, errors: list[str]) -> tuple[dict, list[str]]:
    try:
        validated = model.model_validate(grounded).model_dump()
    except ValidationError as exc:
        errors.append(f"JSON failed schema validation: {exc}")
        return empty(), errors
    return {field: validated[field] for field in fields}, errors


def _ground_parties(value: Any, ocr_text: str, errors: list[str]) -> list[str] | None:
    value = blank_to_none(value)
    if value is None:
        return None
    if isinstance(value, str):
        items = [value]
    elif isinstance(value, list):
        items = value
    else:
        errors.append("Discarded parties because the model did not return a list or a string.")
        return None
    kept: list[str] = []
    for item in items:
        grounded = _ground_string("parties", item, ocr_text, errors)
        if grounded and grounded not in kept:
            kept.append(grounded)
    return kept or None


def _ground_form_fields(names: Any, values: Any, ocr_text: str, errors: list[str]) -> tuple[list[str] | None, list[str | None] | None]:
    if names is None and values is None:
        return None, None
    if not isinstance(names, list):
        errors.append("Discarded field_names because the model did not return a list.")
        return None, None
    aligned_values: list[Any]
    if values is None:
        aligned_values = [None] * len(names)
    elif isinstance(values, list):
        if len(values) > len(names):
            errors.append("Discarded extra field_values that have no field name.")
        aligned_values = list(values[: len(names)])
        while len(aligned_values) < len(names):
            aligned_values.append(None)
    elif len(names) == 1:
        aligned_values = [values]
    else:
        errors.append("Discarded field_values because they were not a list aligned with field_names.")
        aligned_values = [None] * len(names)
    kept_names: list[str] = []
    kept_values: list[str | None] = []
    for name, raw_value in zip(names, aligned_values):
        grounded_name = _ground_string("field_names", name, ocr_text, errors)
        if grounded_name is None:
            continue
        if raw_value is None or (isinstance(raw_value, str) and not raw_value.strip()):
            grounded_value = None
        else:
            grounded_value = _ground_string("field_values", _as_text(raw_value), ocr_text, errors)
        kept_names.append(grounded_name)
        kept_values.append(grounded_value)
    if not kept_names:
        return None, None
    return kept_names, kept_values


def _important_tokens(text: str) -> list[str]:
    tokens: list[str] = []
    for part in text.split():
        token = compact_alnum(part)
        if token:
            tokens.append(token)
    return tokens


def _important_present(text: str, ocr_text: str) -> bool:
    """Keep a copied sentence when OCR split or reordered the same words.

    Contiguous matches stay first. A token check is used only for
    important_information. No word is added.
    """
    if text in ocr_text:
        return True
    collapsed_text = " ".join(text.split())
    collapsed_ocr = " ".join(ocr_text.split())
    if collapsed_text and collapsed_text in collapsed_ocr:
        return True
    compact_text = compact_alnum(text)
    if compact_text and compact_text in compact_alnum(ocr_text):
        return True
    value_tokens = _important_tokens(text)
    ocr_tokens = set(_important_tokens(ocr_text))
    return bool(value_tokens) and all(token in ocr_tokens for token in value_tokens)


_LABEL_PREFIXES = (
    "contract title:",
    "parties:",
    "contract reference:",
    "start date:",
    "end date:",
    "form type:",
    "field name:",
    "field value:",
    "document category:",
    "reference:",
    "date:",
    "issuing organization:",
    "supplier:",
    "invoice number:",
    "invoice date:",
    "due date:",
    "total before tax:",
    "tax amount:",
    "total including tax:",
    "currency:",
)
_SKIP_LINES = {
    "project-generated fixture",
    "not a public dataset",
    "invoice",
    "contract",
    "form",
    "administrative",
    "administrative document",
}


def _is_skipped_header_line(line: str) -> bool:
    """Skip a header, including an OCR split of a skipped header.

    On 2026-12-24, EasyOCR split ``NOT A PUBLIC DATASET`` into ``NOT A`` and
    ``PUBLIC DATASET``. Those fragments were then copied into
    important_information. FUNSD testing_data was not used for this rule.
    """
    lowered = line.casefold()
    if lowered in _SKIP_LINES:
        return True
    compact = compact_alnum(line)
    if len(compact) < 4:
        return False
    for skip in _SKIP_LINES:
        skip_compact = compact_alnum(skip)
        if skip_compact and (compact == skip_compact or compact in skip_compact):
            return True
    return False


def _leftover_important_lines(ocr_text: str, used_values: list[Any]) -> list[str]:
    used = {compact_alnum(str(value)) for value in used_values if value}
    leftover: list[str] = []
    for raw in ocr_text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if _is_skipped_header_line(line):
            continue
        lowered = line.casefold()
        if any(lowered.startswith(prefix) for prefix in _LABEL_PREFIXES):
            continue
        compact = compact_alnum(line)
        if compact and compact in used:
            continue
        leftover.append(line)
    return _skip_wrapped_lines(leftover)


def _skip_wrapped_lines(lines: list[str]) -> list[str]:
    """Drop OCR wraps of a skipped banner, such as 'NOT A' then 'PUBLIC DATASET'."""
    kept: list[str] = []
    index = 0
    while index < len(lines):
        skipped = False
        for width in (3, 2):
            chunk = lines[index : index + width]
            if len(chunk) == width and " ".join(chunk).casefold() in _SKIP_LINES:
                index += width
                skipped = True
                break
        if skipped:
            continue
        kept.append(lines[index])
        index += 1
    return kept


def _recover_important(
    current: str | None,
    ocr_text: str,
    used_values: list[Any],
    errors: list[str],
) -> str | None:
    """Fill or complete important_information from leftover OCR prose.

    A recovered value is copied from OCR lines that are not schema labels.
    Long documents are left unchanged. No word is added.
    """
    leftover = _leftover_important_lines(ocr_text, used_values)
    if not leftover or len(leftover) > 3:
        return current
    joined = " ".join(leftover).strip().rstrip("_").strip()
    tokens = _important_tokens(joined)
    if len(tokens) < 4 or len(tokens) > 20:
        return current
    leftover_tokens = set(tokens)
    if current is None:
        errors.append("Recovered important_information from leftover OCR text.")
        return joined
    current_tokens = set(_important_tokens(current))
    if current_tokens and current_tokens < leftover_tokens and len(leftover_tokens) >= len(current_tokens) + 2:
        errors.append("Completed important_information from leftover OCR text.")
        return joined
    return current


def _align_important_to_ocr(value: str | None, ocr_text: str, errors: list[str]) -> str | None:
    """Keep OCR spelling for punctuation that the model added or that OCR swapped.

    An apostrophe absent from OCR is removed. A trailing OCR '_' or ':' is
    restored as a sentence stop only when the remaining words are in the OCR text.
    """
    if not value:
        return value
    aligned = value
    if "'" not in ocr_text and "’" not in ocr_text and ("'" in aligned or "’" in aligned):
        aligned = aligned.replace("'", "").replace("’", "")
        errors.append("Removed an apostrophe from important_information because it is absent from the OCR text.")
    stripped = aligned.rstrip()
    body = None
    if stripped.endswith("_") and "_" in ocr_text:
        body = stripped[:-1].rstrip()
    elif stripped.endswith(":"):
        body = stripped[:-1].rstrip()
    if body:
        body_tokens = _important_tokens(body)
        ocr_tokens = set(_important_tokens(ocr_text))
        if body_tokens and all(token in ocr_tokens for token in body_tokens):
            aligned = body + "."
            errors.append("Restored the final stop of important_information from OCR punctuation.")
    return aligned


def _ground_important(value: Any, ocr_text: str, errors: list[str]) -> str | None:
    value = blank_to_none(value)
    if value is None:
        return None
    if isinstance(value, list):
        kept = []
        for item in value:
            grounded = _ground_important(item, ocr_text, errors)
            if grounded:
                kept.append(grounded)
        return "\n".join(kept) if kept else None
    text = str(value).strip()
    if not text:
        return None
    if _important_present(text, ocr_text):
        return text
    errors.append(
        f"Discarded important_information because {text!r} is not present in the OCR text."
    )
    return None


def _as_text(value: Any) -> str:
    if isinstance(value, bool):
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    if isinstance(value, int):
        return str(value)
    return str(value).strip()
