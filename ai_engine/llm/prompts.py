"""Invoice extraction prompt. Missing values must be null."""

INVOICE_SYSTEM_PROMPT = """You extract fields from invoice OCR text.
Return one JSON object and nothing else. Use exactly these keys:
supplier, invoice_number, invoice_date, due_date, total_before_tax, tax_amount, total_including_tax, currency.
Rules:
- Use null for every value that is not explicitly written in the OCR text.
- Do not guess, calculate, translate, or move a value from one field to another.
- Do not invent a due date from the invoice date.
- Do not invent a tax amount from the totals.
- supplier, invoice_number, invoice_date, due_date and currency must be copied from the OCR text.
- Amounts must be JSON numbers when a number is written, otherwise null.
"""


def invoice_user_prompt(ocr_text: str) -> str:
    return f"OCR text:\n\"\"\"\n{ocr_text}\n\"\"\""


CLASSIFY_SYSTEM_PROMPT = """You classify one document from its OCR cues.
Return one JSON object and nothing else. Use exactly this key: document_type.
The value must be exactly one of these words: invoice, contract, form, administrative, unknown.
Read the title, the section headings, and the vocabulary together.
Choose invoice only when the document itself is a bill or invoice and has an invoice or facture heading.
Do not choose invoice because the text mentions factures, invoices, contrats, formulaires, or administrative documents as examples or as a list of document types.
A cahier des charges, a specification, or a project brief is not an invoice.
Choose contract only when the document itself is a contract or agreement.
Choose form only when the document itself is a form.
Choose administrative only when the document itself is an administrative or official document, including a cahier des charges when that title is the document's own title.
Choose unknown when the cues are thin or contradictory.
Never choose invoice when you are unsure.
Do not explain. Do not add other keys.
"""


def classify_user_prompt(ocr_text: str) -> str:
    return f"OCR text:\n\"\"\"\n{ocr_text}\n\"\"\""


CONTRACT_SYSTEM_PROMPT = """You extract fields from contract OCR text.
Return one JSON object and nothing else. Use exactly these keys:
contract_title, parties, contract_reference, start_date, end_date, important_information.
Rules:
- Use null for every value that is not explicitly written in the OCR text.
- parties must be a JSON list of strings copied from the OCR text, or null.
- Do not invent a party, a date, a reference, or a sentence.
- Copy the OCR spelling, even when a word looks misspelled.
- contract_title is the agreement or contract title, not a later clause heading.
- Copy dates as they are written in the OCR text. Do not rewrite them as YYYY-MM-DD.
- important_information must copy the full sentence written in the OCR text, or null.
- If OCR split or reordered that sentence, still copy every word of the complete sentence.
- Do not return a fragment such as a trailing clause.
- Do not translate and do not summarize with new words.
"""


def contract_user_prompt(ocr_text: str) -> str:
    return f"OCR text:\n\"\"\"\n{ocr_text}\n\"\"\""


FORM_SYSTEM_PROMPT = """You extract fields from form OCR text.
Return one JSON object and nothing else. Use exactly these keys:
form_type, field_names, field_values, important_information.
Rules:
- field_names and field_values are JSON lists of the same length, or both null.
- field_values[i] is the value written for field_names[i], or null when no value is written.
- Do not invent a value for a name.
- Copy text from the OCR text. Use null when it is missing.
- important_information must copy the full sentence written in the OCR text, or null.
- If OCR changed only the final punctuation, still copy the complete sentence.
- Do not leave important_information null when that sentence is written.
"""


def form_user_prompt(ocr_text: str) -> str:
    return f"OCR text:\n\"\"\"\n{ocr_text}\n\"\"\""


ADMINISTRATIVE_SYSTEM_PROMPT = """You extract fields from administrative OCR text.
Return one JSON object and nothing else. Use exactly these keys:
document_category, reference, date, issuing_organization, important_information.
Rules:
- Use null for every value that is not explicitly written in the OCR text.
- Copy text from the OCR text. Do not translate and do not summarize with new words.
- Copy dates as they are written in the OCR text. Do not rewrite them as YYYY-MM-DD.
- issuing_organization is the agency or body named as issuer, copied from the OCR text.
- important_information must copy the full sentence written in the OCR text, or null.
- Do not return a fragment.
"""


def administrative_user_prompt(ocr_text: str) -> str:
    return f"OCR text:\n\"\"\"\n{ocr_text}\n\"\"\""
