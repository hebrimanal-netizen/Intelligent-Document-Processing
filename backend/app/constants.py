"""Official categories and workflow statuses.

unknown is a refusal / inconclusive classification, not a fifth business category.
"""

from __future__ import annotations

OFFICIAL_CATEGORIES = ("invoice", "contract", "form", "administrative")
PIPELINE_TYPES = OFFICIAL_CATEGORIES + ("unknown",)

WORKFLOW_STATUSES = (
    "uploaded",
    "processing",
    "processed",
    "pending_review",
    "validated",
    "rejected",
    "failed",
)

PIPELINE_STATUSES = ("processed", "partial", "failed")

HUMAN_DECISIONS = ("validated", "rejected", "pending_review")

PENDING_WORKFLOW = ("uploaded", "processing", "pending_review")
TREATED_WORKFLOW = ("processed", "pending_review", "validated", "rejected")

CATEGORY_LABELS_FR = {
    "invoice": "Factures",
    "contract": "Contrats",
    "form": "Formulaires",
    "administrative": "Documents administratifs",
    "unknown": "Classification non concluante",
}
