"""Split OCR text by page and merge grounded fields. No model is called here."""

from __future__ import annotations

from ai_engine.cleaning.data_cleaner import compact_alnum


def split_page_texts(page_texts: list[str], max_chars: int, max_chunks: int) -> tuple[list[dict], list[str]]:
    """Return LLM chunks and notes. Empty pages are skipped.

    Each chunk keeps its page number and the full page text used for grounding.
    A page that fits in max_chars stays one chunk. A longer page is cut into
    pieces of at most max_chars. The same piece is sent once. Extra pages
    beyond max_chunks are not returned.
    """
    chunks: list[dict] = []
    notes: list[str] = []
    seen: dict[str, int] = {}
    limit = max(1, max_chars)
    budget = max(1, max_chunks)
    for page_number, text in enumerate(page_texts, start=1):
        body = text.strip()
        if not body:
            continue
        if len(body) <= limit:
            pieces = [body]
        else:
            pieces = [body[start : start + limit] for start in range(0, len(body), limit)]
            notes.append(
                f"Page {page_number} was split into {len(pieces)} LLM chunks of at most {limit} characters."
            )
        for piece in pieces:
            previous = seen.get(piece)
            if previous is not None:
                notes.append(
                    f"Page {page_number} repeats the text already sent for page {previous} "
                    "and was not sent again."
                )
                continue
            if len(chunks) >= budget:
                notes.append(
                    f"The LLM chunk limit is {budget}. Text from page {page_number} onward was not sent."
                )
                return chunks, notes
            seen[piece] = page_number
            chunks.append({"page_number": page_number, "text": piece, "page_text": body})
    return chunks, notes


def _compatible_strings(values: list[object]) -> str | None:
    texts = [str(value).strip() for value in values if isinstance(value, str) and str(value).strip()]
    if len(texts) != len(values) or not texts:
        return None
    compact = [compact_alnum(text) for text in texts]
    if any(not item for item in compact):
        return None
    longest = max(range(len(texts)), key=lambda index: len(compact[index]))
    host = compact[longest]
    if all(item in host for item in compact):
        return texts[longest]
    return None


def merge_extracted_fields(partials: list[dict], fields: tuple[str, ...] | list[str]) -> tuple[dict, list[str]]:
    """Keep one grounded value. Compatible strings keep the longest copy.

    Conflicting invoice numbers and amounts still become null. The first
    grounded list is kept so a later noisy chunk does not erase parties.
    """
    merged = {field: None for field in fields}
    errors: list[str] = []
    for field in fields:
        seen: list[object] = []
        for partial in partials:
            value = partial.get(field)
            if value is None:
                continue
            if value not in seen:
                seen.append(value)
        if len(seen) == 1:
            merged[field] = seen[0]
        elif len(seen) > 1:
            if all(isinstance(value, list) for value in seen):
                merged[field] = seen[0]
                errors.append(
                    f"Field {field} conflicted across chunks. The first grounded list was kept. Values: {seen!r}."
                )
                continue
            compatible = _compatible_strings(seen)
            if compatible is not None:
                merged[field] = compatible
                errors.append(
                    f"Field {field} had compatible copies across chunks. The longest OCR copy was kept."
                )
                continue
            errors.append(
                f"Field {field} conflicted across chunks and was set to null. Values: {seen!r}."
            )
    return merged, errors
