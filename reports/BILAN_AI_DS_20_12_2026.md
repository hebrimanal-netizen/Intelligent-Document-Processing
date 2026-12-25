# Bilan IA — 20 décembre 2026

Racine : `F:\Intelligent-Document-Processing`. Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`. Aucun JSON historique n’a été réécrit. Aucun modèle, dataset, venv ou preuve n’a été supprimé. `backend/`, `frontend/`, bases, Celery et n8n n’ont pas été touchés. Le registre et le fichier d’échange n’ont pas été modifiés. Aucun processus n’a été fermé.

Les reprises du 19 décembre et du 20 décembre au matin n’avaient créé aucun fichier dans `reports/` ni dans `F:\idp-data\results`. `BILAN_AI_DS_19_12_2026.md` est absent. Ce fichier est le premier bilan de cette reprise.

## Fichiers déjà présents avant cette exécution

Aucun fichier de `reports/` ni de `F:\idp-data\results` n’a une date de modification au 19 ou au 20 décembre.

Derniers résultats déjà présents :

| Fichier | Octets | Date |
| --- | ---: | --- |
| `F:\idp-data\results\layoutlm_inference_2026-12-12.json` | 1332 | 2026-12-12 19:38:32 |
| `F:\idp-data\results\ocr_tesseract_synthetic_2026-12-18.json` | 5250 | 2026-12-18 19:58:05 |
| `F:\idp-data\results\qwen_f_storage_2026-12-18.json` | 603 | 2026-12-18 19:49:04 |
| `F:\idp-data\results\donut_inference_2026-12-18.json` | 965 | 2026-12-18 19:21:29 |
| `F:\idp-data\results\llama_inference_2026-12-18.json` | 960 | 2026-12-18 19:21:28 |
| `F:\idp-data\results\mistral_inference_2026-12-18.json` | 927 | 2026-12-18 19:21:29 |

`ocr_compare_2026-12-20.json` et `qwen_from_f_2026-12-20.json` n’existaient pas. Ils n’ont pas été créés : aucune comparaison OCR ni aucune inférence Qwen n’a été lancée.

## Mesures, séparées

F: libre au début de cette exécution : **19 194 245 120 octets**. Après les tests légers : **19 194 228 736 octets**. La réserve de 10 Go (10 737 418 240 octets) est tenue. Volume F: : `HealthStatus=Warning`, `OperationalStatus=Spot Fix Needed`. Aucun `chkdsk` n’a été lancé.

RAM, `Win32_OperatingSystem.FreePhysicalMemory`, en Mo :

- Début : 2 892 588 Ko, soit **2 824,79 Mo**.
- Avant OCR : 2 828 536 Ko, soit **2 762,24 Mo**.
- Avant Qwen : 2 825 560 Ko, soit **2 759,34 Mo**.
- Avant Donut : 2 821 236 Ko, soit **2 755,11 Mo**.
- Avant Llama : 2 803 088 Ko, soit **2 737,39 Mo**.
- Avant Mistral : 2 746 512 Ko, soit **2 682,14 Mo**.
- Avant le contrôle LayoutLM sans chargement : **1 419,3 Mo**.
- Fin : 615 232 Ko, soit **600,81 Mo**.

## Chemins

`OLLAMA_MODELS` du processus de cette session et de l’utilisateur : `F:\idp-models\ollama`. Machine : vide.

Le processus `ollama.exe` en cours, PID 22176, démarré le 2026-12-20 13:12:03, a écrit dans `C:\Users\info\AppData\Local\Ollama\server.log` : `OLLAMA_MODELS:C:\\Users\\info\\.ollama\\models`. `ollama list` montre `qwen2.5:1.5b`. Une inférence Qwen depuis F: n’est donc pas confirmée. Ollama n’a pas été redémarré.

Chemins présents : EasyOCR `F:\idp-models\easyocr`, Paddle `F:\idp-models\paddleocr`, LayoutLM `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased`, Tesseract `F:\Tesseract-OCR\tesseract.exe`, copie Ollama `F:\idp-models\ollama`. Donut `F:\idp-models\huggingface\naver-clova-ix-donut-base` : absent.

Le code du projet pointe déjà EasyOCR, Paddle, Hugging Face et Tesseract vers F:. Aucun chemin d’écriture vers `C:\Users\info\.cache` ou `.paddleocr` n’a été trouvé dans `ai_engine`. Aucun correctif de cache n’a été appliqué aujourd’hui. Les lanceurs du 18 décembre refusent déjà de réécrire une preuve existante.

## Expériences

| Technologie | Cette fois | Preuve |
| --- | --- | --- |
| EasyOCR / PaddleOCR / Tesseract, comparaison | non exécutée | RAM 2 762,24 Mo, sous 3 500 Mo. Aucun moteur chargé. Pas de `ocr_compare_2026-12-20.json`. |
| Tesseract, six fixtures synthétiques | non recalculé | `F:\idp-data\results\ocr_tesseract_synthetic_2026-12-18.json` : CER moyen 0.0024242424242424242, WER moyen 0.01818181818181818. |
| EasyOCR FUNSD 50 | non rescoré | `tests/ai/funsd_test50_original_pixels.json` : CER 0.5569094704946305, WER 0.7694541964481126. |
| PaddleOCR | non relancé | `tests/ai/paddle_invoice_2026-12-10.json`, `executed` true. |
| Qwen `qwen2.5:1.5b` | listé, non inféré | RAM 2 759,34 Mo, sous 4 000 Mo. Le serveur en cours journalise les modèles sur C:. Pas de `qwen_from_f_2026-12-20.json`. |
| LayoutLM | preuve du 12/12 conservée | `layoutlm_inference_2026-12-12.json` lu, `executed` true, 1 332 octets, 2026-12-12 19:38:32, non réécrit. Contrôle d’adaptateur sans `torch` ni `transformers` : tête de classification absente ; sans boîte, `boxes` vaut `None` ; `run_layoutlm` a refusé le chargement. |
| Donut | non téléchargé, non inféré | Poids absents. RAM 2 755,11 Mo, sous 5 500 Mo. |
| Llama `llama3.2:1b` | non pull, non inféré | RAM 2 737,39 Mo, sous 4 000 Mo. Tag absent de `ollama list`. |
| Mistral `mistral:7b` | non pull, non inféré | RAM 2 682,14 Mo, sous 8 000 Mo. Tag absent de `ollama list`. |

## Tests légers

Le code avait changé le 18 décembre au soir (refus de réécriture des preuves). Lot sans EasyOCR, sans Paddle, sans Qwen, sans FUNSD 50 :

`pytest` Python 3.11.9, `PYTHONDONTWRITEBYTECODE=1`, temporaires `F:\Temp\pytest-2026-12-20` : **76 passed**, 0 failed, 8,59 s.

Fichiers : `test_metrics.py`, `test_schemas_grounding.py`, `test_empty_invoice_outcome.py`, `test_classification_cues.py`, `test_chunk_merge.py`, `test_paddle_interface.py`, `test_ocr_language.py`, `test_heavy_model_guard.py`, `test_local_weights_not_loaded.py`, `test_document_ai_availability.py`, `test_ollama_model_choice.py`, `test_tesseract_engine.py`, `test_cleaning.py`, `test_preprocessing.py`, `test_max_pages.py`, `test_known_ocr_categories.py`.

## Classification et extraction

Les JSON `real_invoice_after_classifier.json`, `real_generated_contract_after_classifier.json`, `real_generated_form_after_classifier.json`, `real_generated_administrative_after_classifier.json`, `real_empty_document.json`, `real_unknown_mention_memo.json` et `real_cdc_not_invoice.json` portent un `document_type` prédit. Ils n’écrivent pas d’étiquette de référence. Aucun fichier de vérité séparé n’a été trouvé. Accuracy, precision, recall et F1 de classification n’ont pas été calculés. Exact Match et F1 d’extraction n’ont pas été calculés. `unknown` reste un refus, pas une catégorie.

## Limites

La RAM libre est restée sous tous les seuils de chargement. Le volume F: signale un spot fix. Le serveur Ollama en cours journalise `C:\Users\info\.ollama\models`. Donut, Llama et Mistral restent non exécutés.

## Prochaines étapes

Remesurer la RAM. Comparer EasyOCR, PaddleOCR et Tesseract seulement au-dessus de 3 500 Mo. Relancer Qwen seulement au-dessus de 4 000 Mo et seulement si le serveur en cours sert les blobs de F:. Ne pas télécharger Donut sous 5 500 Mo. Ne pas pull Llama ni Mistral sous leurs seuils.
