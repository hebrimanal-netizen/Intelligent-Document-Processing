"""Print the saved 50-image table. Does not recompute scores."""

import json
from pathlib import Path

old5 = json.loads(Path("tests/ai/funsd_test_subset_scores.json").read_text(encoding="utf-8"))
old15 = json.loads(Path("tests/ai/funsd_test_slice15_original_pixels.json").read_text(encoding="utf-8"))
new = json.loads(Path("tests/ai/funsd_test50_original_pixels.json").read_text(encoding="utf-8"))
print("old5", old5["subset_cer_mean"], old5["subset_wer_mean"], len(old5["files"]))
print("old15", old15["subset_cer_mean"], old15["subset_wer_mean"], len(old15["files"]))
print("new", new["subset_cer_mean"], new["subset_wer_mean"], len(new["files"]), new.get("preprocess"))
ranked = sorted(new["files"], key=lambda row: row["cer"], reverse=True)
hard = ranked[0]
print("HARDEST", hard["filename"], hard["cer"], hard["wer"])
print("REF", hard["reference_text"][:220].replace("\n", " "))
print("HYP", hard["hypothesis_text"][:220].replace("\n", " | "))
for row in new["files"]:
    print(row["filename"], row["cer"], row["wer"])
