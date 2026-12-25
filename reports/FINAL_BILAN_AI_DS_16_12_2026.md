# Bilan IA et data science — 16 décembre 2026

Contrôle du 16 décembre 2026 sur `F:\Intelligent-Document-Processing`. Les bilans du 10, du 11 et du 12 décembre n’ont pas été réécrits. Aucun fichier n’a été supprimé.

Le travail a continué avec des chemins absolus F:. Le shell des tests avait pour répertoire `F:\Intelligent-Document-Processing`. Interpréteur : `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe` (Python 3.11.9). Le module importé était `F:\Intelligent-Document-Processing\ai_engine\__init__.py`.

Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`. FUNSD non recalculé : CER 0.5569094704946305, WER 0.7694541964481126. PaddleOCR, Tesseract, EasyOCR et Qwen n’ont pas été relancés. Quatre catégories. Aucun LLM cloud.

## Mesures

Mémoire physique libre, `Win32_OperatingSystem.FreePhysicalMemory`. Total visible : 16 024,3 Mo. Seuil LayoutLM : 3 500 Mo. Décision du matin : 1 673 776 Ko, soit 1 634,5 Mo. Reprise, avant le pytest confirmé : 666 508 Ko, soit 650,9 Mo. Les deux sont sous 3 500 Mo. Aucun modèle n’a été chargé (pas de Paddle, pas de `from_pretrained`, pas d’EasyOCR, pas de Donut, pas d’appel Ollama).

F: libre au début : 22 004 699 136 octets (20,49 Go). Après les écritures de code : 22 004 674 560 octets. À la reprise : 22 004 662 272 octets (20,49 Go). La réserve de 10 Go est tenue. `OLLAMA_MODELS` du processus est vide. `HF_HOME` du processus était vide avant les tests. `F:\idp-models\ollama` est absent.

## Déjà en place, non refait

- `ai_engine/document_ai/common.py` ne consulte un cache Hugging Face que si `HF_HOME` est sur F:.
- `ai_engine/ocr/tesseract_engine.py` ne retient que `F:\Tesseract-OCR\tesseract.exe`, ou un `tesseract` déjà résolu sur F:. Le binaire est présent.
- Donut prévoit `F:\idp-models\huggingface\naver-clova-ix-donut-base`. Ce dossier n’existe pas, pas plus que `F:\idp-models\donut`. Statut : poids absents.

Les lanceurs du 12 décembre ont les bons chemins : `F:\idp-envs\dl\Scripts\python.exe` existe, le script Python visé existe, les poids LayoutLM sont à `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased\pytorch_model.bin` (453 093 832 octets, horodaté 2026-12-10 20:35:17). RAM sous 3 500 Mo : les lanceurs n’ont pas été démarrés. Ils n’ont donc pas réécrit les JSON du 12 décembre.

## Correctifs de cette session

Trois trous empêchaient d’activer une techno sans toucher au défaut EasyOCR + Qwen :

- PaddleOCR était construit sans dossier de poids. La bibliothèque utilise alors `C:\Users\info\.paddleocr` et peut y télécharger. L’appel explicite pointe maintenant vers les dossiers du 10 décembre : `F:\idp-models\paddleocr\det\en_PP-OCRv3_det_infer`, `rec\en_PP-OCRv4_rec_infer`, `cls\ch_ppocr_mobile_v2.0_cls_infer`. Si un fichier `inference.pdmodel` ou `inference.pdiparams` manque, l’import n’a pas lieu et aucun texte n’est produit.
- EasyOCR envoyait le réseau utilisateur vers `~/.EasyOCR` sur C:. Le répertoire suit maintenant le dossier de modèles, par défaut `F:\idp-models\easyocr\user_network`. Un dossier de modèles hors de F: refuse le chargement. La langue par défaut reste l’anglais.
- LayoutLM, sans une boîte par jeton, laissait Transformers 4.46 remplir `bbox` avec des zéros. L’appel s’arrête avant l’import. `run_layoutlm` et `run_donut` posent, juste avant l’import, `HF_HOME`, `HUGGINGFACE_HUB_CACHE` et `TRANSFORMERS_CACHE` sur `F:\idp-models\huggingface`, avec `HF_HUB_OFFLINE=1` et `TRANSFORMERS_OFFLINE=1`.

## Testé cette session, et préparé mais non exécuté

Testé : le lot unitaire léger ci-dessous. Pas d’OCR réel, pas de Qwen, pas de FUNSD.

Préparé, non exécuté cette session (`executed` true n’a pas été produit aujourd’hui) : LayoutLM, Donut, Llama, Mistral. Les JSON du 10, du 11 et du 12 décembre sont inchangés. `layoutlm_inference_2026-12-12.json` reste celui du 2026-12-12 19:38:32 (1 332 octets, `executed` true pour cette date-là seulement). Il n’a pas été réécrit. Aucun `layoutlm_inference_2026-12-16.json` n’a été créé, parce que la RAM était sous 3 500 Mo. Donut reste sous 5 500 Mo et sans poids. Llama et Mistral : pas de `ollama pull`, pas d’appel, `OLLAMA_MODELS` vide.

```text
pytest tests/ai/test_paddle_interface.py tests/ai/test_document_ai_availability.py tests/ai/test_heavy_model_guard.py tests/ai/test_local_weights_not_loaded.py tests/ai/test_ollama_model_choice.py tests/ai/test_classification_cues.py tests/ai/test_schemas_grounding.py tests/ai/test_known_ocr_categories.py tests/ai/test_chunk_merge.py -q --tb=line -p no:cacheprovider
```

Résultat confirmé à la reprise, depuis `F:\Intelligent-Document-Processing`, `PYTHONDONTWRITEBYTECODE=1` : **53 passed**, 0 failed, 15,01 s, code de sortie 0. Les neuf fichiers contiennent 53 tests (le lot du matin du 12 décembre en annonçait 49, avant les tests ajoutés le soir). Un avertissement pytest sur `CallSpec2`, sans échec. L’import des cinq modules corrigés n’a chargé ni `torch`, ni `transformers`, ni `paddle`, ni `easyocr`.

## Fichiers modifiés

Tous sous F: :

- `ai_engine/document_ai/common.py`
- `ai_engine/document_ai/layoutlm_engine.py`
- `ai_engine/document_ai/donut_engine.py`
- `ai_engine/ocr/paddle_ocr_engine.py`
- `ai_engine/ocr/easyocr_engine.py`
- `reports/FINAL_BILAN_AI_DS_16_12_2026.md`
- `reports/CHECKLIST_AI_DS_10_12_2026.md` (section 2026-12-16 ajoutée en fin de fichier)

`backend/`, `frontend/`, Celery, n8n, PostgreSQL et MongoDB n’ont pas été modifiés. Rien n’a été écrit sous `C:\Users\info\Intelligent-Document-Processing`, ni sur D:.
