"""CER, WER, and field exact-match scores.

Dataset scores stay uncomputed when no reference annotations were scored.
These functions do not invent a result for a missing reference.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path


def levenshtein(left: Sequence, right: Sequence) -> int:
    if list(left) == list(right):
        return 0
    if not left:
        return len(right)
    if not right:
        return len(left)
    previous = list(range(len(right) + 1))
    for index, left_item in enumerate(left, start=1):
        current = [index]
        for right_index, right_item in enumerate(right, start=1):
            insert_cost = current[right_index - 1] + 1
            delete_cost = previous[right_index] + 1
            replace_cost = previous[right_index - 1] + (left_item != right_item)
            current.append(min(insert_cost, delete_cost, replace_cost))
        previous = current
    return previous[-1]


def cer(reference: str, hypothesis: str) -> float | None:
    """Character error rate. None when the reference is empty and the hypothesis is not."""
    if reference == "" and hypothesis == "":
        return 0.0
    if reference == "":
        return None
    return levenshtein(list(reference), list(hypothesis)) / len(reference)


def wer(reference: str, hypothesis: str) -> float | None:
    """Word error rate on whitespace-separated tokens. None when the reference has no words."""
    reference_words = reference.split()
    hypothesis_words = hypothesis.split()
    if not reference_words and not hypothesis_words:
        return 0.0
    if not reference_words:
        return None
    return levenshtein(reference_words, hypothesis_words) / len(reference_words)


def field_scores(predicted: dict, gold: dict, fields: Sequence[str]) -> dict:
    """Exact-match precision, recall, and F1. Matching nulls are true negatives and are not counted."""
    true_positive = 0
    false_positive = 0
    false_negative = 0
    for field in fields:
        guess = predicted.get(field)
        truth = gold.get(field)
        if guess == truth:
            if truth is not None:
                true_positive += 1
            continue
        if guess is not None:
            false_positive += 1
        if truth is not None:
            false_negative += 1
    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else None
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else None
    if precision is None or recall is None or precision + recall == 0:
        f1 = None
    else:
        f1 = 2 * precision * recall / (precision + recall)
    return {
        "computed": True,
        "tp": true_positive,
        "fp": false_positive,
        "fn": false_negative,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def unevaluated(reason: str) -> dict:
    return {
        "computed": False,
        "reason": reason,
        "cer": None,
        "wer": None,
        "precision": None,
        "recall": None,
        "f1": None,
    }


def evaluate_annotation_file(path: Path) -> dict:
    if not path.is_file():
        return unevaluated("No reference annotations file was found. The score was not computed.")
    return unevaluated(
        f"Reference file {path.name} exists, but no hypothesis was scored from it. The score was not computed."
    )
