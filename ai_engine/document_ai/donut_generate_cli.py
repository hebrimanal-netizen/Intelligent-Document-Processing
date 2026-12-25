"""Donut generate entry point for the dl interpreter on F:.

The project Python does not import transformers. This module is started only
by generate_donut_page. It writes one JSON object and invents no field.
"""

from __future__ import annotations

import gc
import json
import os
import sys
from pathlib import Path

os.environ["HF_HOME"] = r"F:\IDP_Models\Donut\cache"
os.environ["HUGGINGFACE_HUB_CACHE"] = r"F:\IDP_Models\Donut\cache\hub"
os.environ["TRANSFORMERS_CACHE"] = r"F:\IDP_Models\Donut\cache"
os.environ["TORCH_HOME"] = r"F:\IDP_Models\Donut\cache"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

TASK_TOKEN = "<s_synthdog>"


def _clean(sequence: str, processor) -> str:
    return (
        sequence.replace(processor.tokenizer.eos_token, "")
        .replace(processor.tokenizer.pad_token, "")
        .replace(TASK_TOKEN, "")
        .strip()
    )


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(json.dumps({"executed": False, "text": "", "reason": "Expected model_dir, image_path, out_json."}))
        return 2
    model_dir = Path(argv[1])
    image_path = Path(argv[2])
    out_path = Path(argv[3])
    payload = {"executed": False, "text": "", "reason": None, "model_dir": str(model_dir)}
    if model_dir.drive.upper() != "F:" or image_path.drive.upper() != "F:" or out_path.drive.upper() != "F:":
        payload["reason"] = "Donut generate refused a path outside F:."
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return 1
    try:
        import torch
        from PIL import Image
        from transformers import DonutProcessor, VisionEncoderDecoderModel

        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        torch.backends.mkldnn.enabled = False
        processor = DonutProcessor.from_pretrained(str(model_dir), local_files_only=True)
        model = VisionEncoderDecoderModel.from_pretrained(str(model_dir), local_files_only=True)
        model.to("cpu")
        model.eval()
        image = Image.open(image_path).convert("RGB")
        pixel_values = processor(image, return_tensors="pt").pixel_values
        task_id = processor.tokenizer.convert_tokens_to_ids(TASK_TOKEN)
        with torch.inference_mode():
            outputs = model.generate(
                pixel_values,
                decoder_input_ids=torch.tensor([[task_id]]),
                max_length=128,
                pad_token_id=processor.tokenizer.pad_token_id,
                eos_token_id=processor.tokenizer.eos_token_id,
                use_cache=True,
                num_beams=1,
                bad_words_ids=[[processor.tokenizer.unk_token_id]],
                return_dict_in_generate=True,
            )
        sequence = processor.batch_decode(outputs.sequences)[0]
        text = _clean(sequence, processor)
        payload["raw_sequence"] = sequence
        payload["text"] = text
        payload["task_token"] = TASK_TOKEN
        payload["task_token_id"] = int(task_id)
        if text:
            payload["executed"] = True
            payload["reason"] = (
                "Donut decoder output on one page. This is not grounded field extraction."
            )
        else:
            payload["reason"] = "Donut generate returned no text after cleaning. No text was invented."
        del model, processor, pixel_values, outputs, image
        gc.collect()
    except Exception as exc:
        payload["reason"] = f"{type(exc).__name__}: {exc}"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if payload.get("executed") else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
