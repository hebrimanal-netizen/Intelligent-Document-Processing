# Validation du pipeline IA — 20 décembre 2026

Chaîne `process_document` :

1. `prepare_document`
2. `extract_text` — EasyOCR par défaut, Tesseract ou PaddleOCR en override
3. `analyze_document` — LayoutLM si possible, sinon Donut generate si RAM ≥ 5 500 Mo
4. `classify_document` — Qwen si le type n’est pas fourni
5. `extract_document` — LLM puis grounding et récupération `important_information`
6. `extract_keywords` — YAKE
7. JSON : `document_type`, `extracted_data`, `keywords`, `errors`

## Vérifié dans cette passe, sans EasyOCR ni Qwen

- moteur OCR inconnu : échec, texte vide
- fichier absent, suffixe invalide, PDF endommagé : preuves et tests
- Tesseract réel sur `sample_invoice_rendered.png`
- récupération contrat et formulaire sur OCR stocké
- YAKE anglais, français, vide, quatre catégories

## Tests

Lot léger : **102 passed**, 0 failed, 27,36 s. Preuve : `results\pytest_light_2026-12-20_mission.json`.

Tests lourds non relancés : RAM sous les seuils EasyOCR / Qwen. Fixtures 07/12/2026 inchangées.
