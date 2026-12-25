# Intégration des modèles — 20 décembre 2026

## Intégrés au pipeline `process_document`

| Composant | Rôle |
| --- | --- |
| EasyOCR | OCR par défaut |
| PaddleOCR | override `ocr_engine=paddleocr` ; paquet absent du Python projet, refus sans texte inventé |
| Tesseract | override `ocr_engine=tesseract` ; lecture réelle facture PNG à 16:57:32 |
| Qwen `qwen2.5:1.5b` | classification et extraction JSON |
| YAKE 0.7.1 | mots-clés après OCR |
| Grounding | `null` si absent ; récupération `important_information` depuis l’OCR restant |
| Donut | generate d’analyse si RAM ≥ 5 500 Mo ; ne remplace pas EasyOCR |
| LayoutLM | inspection et forward si `transformers` et RAM le permettent ; pas de classe |

## Sélectionnables, pas le défaut

- Llama `llama3.2:1b` via `OLLAMA_MODEL`
- PaddleOCR et Tesseract via `ocr_engine` ou `AI_OCR_ENGINE`

## Non intégré

- Mistral `mistral:7b` : manifeste absent. Non téléchargé.

## Chemins

- Ollama : `F:\Intelligent-Document-Processing\models\ollama`
- EasyOCR : `F:\Intelligent-Document-Processing\models\easyocr`
- PaddleOCR : `F:\Intelligent-Document-Processing\models\paddleocr`
- LayoutLM / Donut : `F:\Intelligent-Document-Processing\models\huggingface`
- YAKE : `F:\idp-envs\yake`
- Junction : `F:\Intelligent-Document-Processing\environments` → `F:\idp-envs`
