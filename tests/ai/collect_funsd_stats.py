"""Write FUNSD file statistics. Does not run OCR and does not rewrite annotations."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ai_engine.datasets.funsd import validate_funsd

report = validate_funsd()
report["issues_sample"] = report["issues"][:20]
report["issue_count"] = len(report["issues"])
del report["issues"]
destination = ROOT / "tests" / "ai" / "funsd_validation_stats.json"
destination.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: report[k] for k in ("counts", "empty_word_entities", "bad_word_boxes", "word_count", "entity_labels", "shared_stems", "issue_count", "validation_directory_present")}, ensure_ascii=False))
