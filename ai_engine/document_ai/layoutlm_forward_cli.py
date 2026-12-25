"""LayoutLM forward pass for the dl interpreter on F:.

The project Python does not import transformers. This module is started only
by run_layoutlm. It writes one JSON object, creates no classification head,
and invents no class.
"""

from __future__ import annotations

import gc
import json
import os
import sys
from pathlib import Path

os.environ["HF_HOME"] = r"F:\IDP_Models\LayoutLMv3\cache"
os.environ["HUGGINGFACE_HUB_CACHE"] = r"F:\IDP_Models\LayoutLMv3\cache\hub"
os.environ["TRANSFORMERS_CACHE"] = r"F:\IDP_Models\LayoutLMv3\cache"
os.environ["TORCH_HOME"] = r"F:\IDP_Models\LayoutLMv3\cache"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


def _align_boxes(tokenizer, tokens: list[str], boxes: list[list[int]], encoded) -> list[list[int]] | None:
    word_ids = encoded.word_ids(batch_index=0)
    token_boxes: list[list[int]] = []
    for index, word_id in enumerate(word_ids):
        if word_id is None:
            if index == 0:
                token_boxes.append([0, 0, 0, 0])
            else:
                token_boxes.append([1000, 1000, 1000, 1000])
            continue
        if word_id < 0 or word_id >= len(boxes):
            return None
        token_boxes.append([int(v) for v in boxes[word_id]])
    if len(token_boxes) != int(encoded["input_ids"].shape[1]):
        return None
    return token_boxes


def run_forward(model_dir: str, tokens: list[str], boxes: list[list[int]]) -> dict:
    from transformers import LayoutLMModel, LayoutLMTokenizerFast
    import torch

    tokenizer = LayoutLMTokenizerFast.from_pretrained(model_dir, local_files_only=True)
    encoded = tokenizer(
        tokens,
        is_split_into_words=True,
        return_tensors="pt",
        truncation=True,
        max_length=512,
    )
    token_boxes = _align_boxes(tokenizer, tokens, boxes, encoded)
    if token_boxes is None:
        return {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": "LayoutLM boxes do not match the token ids. No boxes were invented.",
        }
    model = LayoutLMModel.from_pretrained(model_dir, local_files_only=True)
    model.eval()
    with torch.no_grad():
        output = model(
            input_ids=encoded["input_ids"],
            attention_mask=encoded["attention_mask"],
            token_type_ids=encoded.get("token_type_ids"),
            bbox=torch.tensor([token_boxes], dtype=torch.long),
        )
    hidden = output.last_hidden_state
    payload = {
        "status": "completed",
        "executed": True,
        "text": "",
        "note": "Forward pass only. This is not field extraction and not a document class.",
        "sequence_length": int(hidden.shape[1]),
        "hidden_size": int(hidden.shape[2]),
        "classification_head_created": False,
        "logits": None,
        "predicted_class": None,
    }
    del output, hidden, model, encoded, tokenizer
    gc.collect()
    return payload


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(json.dumps({"executed": False, "reason": "Expected input_json and out_json."}))
        return 2
    in_path = Path(argv[1])
    out_path = Path(argv[2])
    try:
        request = json.loads(in_path.read_text(encoding="utf-8"))
        model_dir = str(request.get("model_dir") or "")
        tokens = list(request.get("tokens") or [])
        boxes = list(request.get("boxes") or [])
        if Path(model_dir).drive.upper() != "F:":
            payload = {
                "status": "unavailable",
                "executed": False,
                "text": "",
                "reason": f"LayoutLM path {model_dir!r} is not on F:.",
            }
        elif not tokens or len(tokens) != len(boxes):
            payload = {
                "status": "not_run",
                "executed": False,
                "text": "",
                "reason": "LayoutLM received no aligned OCR tokens and boxes.",
            }
        else:
            payload = run_forward(model_dir, tokens, boxes)
    except Exception as exc:
        payload = {
            "status": "unavailable",
            "executed": False,
            "text": "",
            "reason": f"LayoutLM local load failed and no weights were downloaded: {exc}",
        }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"executed": payload.get("executed"), "status": payload.get("status")}))
    return 0 if payload.get("executed") else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
