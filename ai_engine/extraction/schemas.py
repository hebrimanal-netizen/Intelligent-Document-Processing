"""Schemas for invoices, contracts, forms, and administrative documents.

Missing fields are null. Unknown documents do not receive invoice fields.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

INVOICE_FIELDS = (
    "supplier",
    "invoice_number",
    "invoice_date",
    "due_date",
    "total_before_tax",
    "tax_amount",
    "total_including_tax",
    "currency",
)

CONTRACT_FIELDS = (
    "contract_title",
    "parties",
    "contract_reference",
    "start_date",
    "end_date",
    "important_information",
)

FORM_FIELDS = (
    "form_type",
    "field_names",
    "field_values",
    "important_information",
)

ADMINISTRATIVE_FIELDS = (
    "document_category",
    "reference",
    "date",
    "issuing_organization",
    "important_information",
)

DOCUMENT_TYPES = ("invoice", "contract", "form", "administrative", "unknown")

FIELDS_BY_TYPE = {
    "invoice": INVOICE_FIELDS,
    "contract": CONTRACT_FIELDS,
    "form": FORM_FIELDS,
    "administrative": ADMINISTRATIVE_FIELDS,
}


def normalize_document_type(value: object) -> str | None:
    """Accept only an exact category label. This is not keyword classification."""
    if not isinstance(value, str):
        return None
    label = value.strip().lower()
    if label in DOCUMENT_TYPES:
        return label
    return None


def empty_invoice() -> dict:
    return {field: None for field in INVOICE_FIELDS}


def empty_contract() -> dict:
    return {field: None for field in CONTRACT_FIELDS}


def empty_form() -> dict:
    return {field: None for field in FORM_FIELDS}


def empty_administrative() -> dict:
    return {field: None for field in ADMINISTRATIVE_FIELDS}


def empty_extracted_data(document_type: str) -> dict:
    builders = {
        "invoice": empty_invoice,
        "contract": empty_contract,
        "form": empty_form,
        "administrative": empty_administrative,
    }
    builder = builders.get(document_type)
    if builder is None:
        return {}
    return builder()


def _blank_string(value: object) -> object:
    if isinstance(value, str) and not value.strip():
        return None
    return value


class InvoiceData(BaseModel):
    model_config = ConfigDict(extra="ignore")

    supplier: str | None = None
    invoice_number: str | None = None
    invoice_date: str | None = None
    due_date: str | None = None
    total_before_tax: int | float | None = None
    tax_amount: int | float | None = None
    total_including_tax: int | float | None = None
    currency: str | None = None

    @field_validator(
        "supplier",
        "invoice_number",
        "invoice_date",
        "due_date",
        "currency",
        mode="before",
    )
    @classmethod
    def empty_string_is_null(cls, value: object) -> object:
        return _blank_string(value)


class ContractData(BaseModel):
    model_config = ConfigDict(extra="ignore")

    contract_title: str | None = None
    parties: list[str] | None = None
    contract_reference: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    important_information: str | None = None

    @field_validator(
        "contract_title",
        "contract_reference",
        "start_date",
        "end_date",
        "important_information",
        mode="before",
    )
    @classmethod
    def empty_string_is_null(cls, value: object) -> object:
        return _blank_string(value)


class FormData(BaseModel):
    model_config = ConfigDict(extra="ignore")

    form_type: str | None = None
    field_names: list[str] | None = None
    field_values: list[str | None] | None = None
    important_information: str | None = None

    @field_validator("form_type", "important_information", mode="before")
    @classmethod
    def empty_string_is_null(cls, value: object) -> object:
        return _blank_string(value)

    @model_validator(mode="after")
    def names_and_values_align(self) -> "FormData":
        if self.field_names is None and self.field_values is None:
            return self
        if self.field_names is None or self.field_values is None:
            raise ValueError("field_names and field_values must both be present or both null")
        if len(self.field_names) != len(self.field_values):
            raise ValueError("field_names and field_values must have the same length")
        return self


class AdministrativeData(BaseModel):
    model_config = ConfigDict(extra="ignore")

    document_category: str | None = None
    reference: str | None = None
    date: str | None = None
    issuing_organization: str | None = None
    important_information: str | None = None

    @field_validator(
        "document_category",
        "reference",
        "date",
        "issuing_organization",
        "important_information",
        mode="before",
    )
    @classmethod
    def empty_string_is_null(cls, value: object) -> object:
        return _blank_string(value)
