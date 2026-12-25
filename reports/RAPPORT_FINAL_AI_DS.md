# Rapport final IA et Data Science — 20 décembre 2026

Racine : `F:\Intelligent-Document-Processing`. Python 3.11.9. JSON Qwen historiques et Donut SynthDoG non réécrits. Fixtures 07/12/2026 inchangées. `backend/`, `frontend/` et `automation/` non modifiés. Rien supprimé. Aucun processus fermé.

Quatre catégories : `invoice`, `contract`, `form`, `administrative`. `unknown` = refus. Champ absent = `null`.

## A. Installation

| Modèle | Installé | Emplacement |
| --- | --- | --- |
| EasyOCR 1.7.2 | oui | `models\easyocr` |
| PaddleOCR 2.8.1 | oui, venv paddle | `models\paddleocr` |
| Tesseract 5.5.3 | oui | `F:\Tesseract-OCR\tesseract.exe` |
| LayoutLM base | oui | `models\huggingface\microsoft-layoutlm-base-uncased` |
| Donut base | oui | `models\huggingface\naver-clova-ix-donut-base` |
| Qwen 2.5 1.5B | oui | `models\ollama` |
| Llama 3.2 1B | oui | `models\ollama` |
| YAKE 0.7.1 | oui | `F:\idp-envs\yake` |
| Mistral 7B | non | manifeste absent |

Mistral : RAM 2 679,52 Mo à 16:57:28, sous 8 000 Mo. Preuve : `results\mistral_install_blocked_2026-12-20_1656.json`.

## B. Intégration

Pipeline : EasyOCR + Qwen + YAKE + grounding. Tesseract et PaddleOCR en override. Donut generate branché, RAM trop basse pour l’exécuter ici. LayoutLM inspecté, pas classifieur. Détail : `reports\INTEGRATION_MODELES.md`.

## C. Évaluation

OCR historique trois moteurs conservé. Tesseract relancé sur la PNG facture : CER/WER normalisés 0.0. Classification stockée 4/4. Extraction historique 21/23 exact. Après récupération OCR : 21/23 exact, 23/23 jetons. Donut quatre fixtures CER/WER normalisés 0.0, non relancé.

## D. Tests

**102 passed**, 0 failed, 27,36 s. Lot léger.

## E. Documentation

Rapports mis à jour. Livraison : `reports\LIVRAISON_FINALE_IA_DATA_SCIENCE.md`.

## F. Tâches restantes

- `mistral:7b` : RAM ≥ 8 000 Mo et 10 Go libres après pull.
- Relances EasyOCR / Donut / LayoutLM / Qwen / Llama : RAM au-dessus des seuils.
- Fine-tuning LayoutLM : tête absente, dataset insuffisant.
- Scores réels à quatre catégories : gold réel absent.

## G. Checklist CDC

Voir `LIVRAISON_FINALE_IA_DATA_SCIENCE.md`. La partie Mistral n’est pas terminée. La mission n’est pas à 100 %.
