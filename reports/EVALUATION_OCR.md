# Évaluation OCR — 20 décembre 2026

Les CER, WER et temps de comparaison viennent de `results\ocr_compare_2026-12-20.json`. Cette comparaison à trois moteurs n’a pas été relancée : RAM sous 3 500 Mo. EasyOCR reste le moteur par défaut.

FUNSD et les fixtures synthétiques restent séparés.

## Chemins vérifiés

| Moteur | Chemin | Version mesurée | Chargement dans cette passe |
| --- | --- | --- | --- |
| EasyOCR | `F:\Intelligent-Document-Processing\models\easyocr` | easyocr 1.7.2, Python projet | non |
| PaddleOCR | `F:\Intelligent-Document-Processing\models\paddleocr` | paddleocr 2.8.1, venv `F:\idp-envs\paddle` | non. Le Python projet n’a pas `paddleocr` |
| Tesseract | `F:\Tesseract-OCR\tesseract.exe` | tesseract v5.5.3.20260724 | oui, une page PNG facture |

## Moyennes synthétiques déjà calculées, non réécrites

| Moteur | CER moyen normalisé | WER moyen normalisé | Temps moyen |
| --- | ---: | ---: | ---: |
| Tesseract | 0.0024242424242424242 | 0.01818181818181818 | 1.3513333333333335 s |
| EasyOCR | 0.04324012392463468 | 0.10321969696969698 | 40.54866666666666 s |
| PaddleOCR | 0.01588784808999625 | 0.08313422688422688 | 7.279166666666665 s |

## Tesseract, 16:57:32, `sample_invoice_rendered.png`

Preuve : `results\tesseract_invoice_png_2026-12-20.json`. `executed` true. 23 lignes. Le moteur a coupé les libellés : `Supplier:` puis `ACME` puis `SA`.

- CER brut 0.09615384615384616, WER brut 0.0
- CER normalisé 0.0, WER normalisé 0.0

Le pipeline accepte `ocr_engine=tesseract` ou `paddleocr`. Un nom inconnu échoue sans texte inventé. EasyOCR reste le défaut.

## FUNSD, 50 images test

Source : `tests\ai\funsd_test50_original_pixels.json`. Non recalculé.

- `subset_cer_mean` : 0.5569094704946305
- `subset_wer_mean` : 0.7694541964481126
