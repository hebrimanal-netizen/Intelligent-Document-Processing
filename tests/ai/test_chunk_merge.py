"""Chunk split and field merge. No model is called."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.llm.chunk_merge import merge_extracted_fields, split_page_texts


def test_pages_stay_whole_until_the_character_cap() -> None:
    chunks, notes = split_page_texts(["page one", "page two"], max_chars=4000, max_chunks=12)
    assert [item["text"] for item in chunks] == ["page one", "page two"]
    assert [item["page_number"] for item in chunks] == [1, 2]
    assert chunks[1]["page_text"] == "page two"
    assert notes == []


def test_a_long_page_is_split_and_later_pages_stop_at_the_chunk_limit() -> None:
    chunks, notes = split_page_texts(["abcdEFGH", "tail"], max_chars=4, max_chunks=2)
    assert [item["text"] for item in chunks] == ["abcd", "EFGH"]
    assert [item["page_number"] for item in chunks] == [1, 1]
    assert all(item["page_text"] == "abcdEFGH" for item in chunks)
    assert any("split into" in note for note in notes)
    assert any("was not sent" in note for note in notes)


def test_a_repeated_page_block_is_sent_once() -> None:
    chunks, notes = split_page_texts(["same block", "same block"], max_chars=4000, max_chunks=12)
    assert len(chunks) == 1
    assert chunks[0]["page_number"] == 1
    assert any("was not sent again" in note for note in notes)


def test_a_value_found_only_on_a_later_page_is_kept() -> None:
    merged, errors = merge_extracted_fields(
        [
            {"supplier": None, "invoice_number": None},
            {"supplier": "Later SA", "invoice_number": None},
        ],
        ("supplier", "invoice_number"),
    )
    assert merged["supplier"] == "Later SA"
    assert merged["invoice_number"] is None
    assert errors == []


def test_agreeing_values_are_kept_and_conflicts_become_null() -> None:
    merged, errors = merge_extracted_fields(
        [
            {"supplier": "ACME SA", "invoice_number": "FAC-001", "due_date": None},
            {"supplier": "ACME SA", "invoice_number": "OTHER", "due_date": None},
        ],
        ("supplier", "invoice_number", "due_date"),
    )
    assert merged["supplier"] == "ACME SA"
    assert merged["invoice_number"] is None
    assert merged["due_date"] is None
    assert len(errors) == 1
    assert "invoice_number" in errors[0]


def test_compatible_organization_names_keep_the_longest_copy() -> None:
    merged, errors = merge_extracted_fields(
        [
            {"issuing_organization": "U.S. Small Business Administration (SBA)"},
            {"issuing_organization": "Small Business Administration"},
        ],
        ("issuing_organization",),
    )
    assert merged["issuing_organization"] == "U.S. Small Business Administration (SBA)"
    assert errors


def test_first_grounded_party_list_is_kept() -> None:
    merged, errors = merge_extracted_fields(
        [
            {"parties": ["George D. Green", "UNION DENTAL CORP"]},
            {"parties": ["Business Affiliate", "JOC"]},
        ],
        ("parties",),
    )
    assert merged["parties"] == ["George D. Green", "UNION DENTAL CORP"]
    assert errors
