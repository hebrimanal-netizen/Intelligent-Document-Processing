# Bilan IA et data science — 12 décembre 2026

Contrôle du 12 décembre 2026 sur la copie `F:\Intelligent-Document-Processing`. Les bilans du 10 et du 11 décembre restent en place. Aucune preuve antérieure n’a été supprimée.

Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`. FUNSD non recalculé : CER 0.5569094704946305, WER 0.7694541964481126. PaddleOCR non relancé. Tesseract non relancé. Quatre catégories, et `unknown` si le texte ne tranche pas. Aucun LLM cloud.

LayoutLM, Donut, Llama et Mistral : préparés, non exécutés. Aucune inférence de cette session n’a `executed` true. Aucun `ollama pull`. Ollama n’a pas été redémarré.

## Mesures

Mémoire physique libre, `Win32_OperatingSystem.FreePhysicalMemory`. Total visible au début : 16024,3 Mo. Seuil de réserve sur F: : 10 737 418 240 octets. Chaque chiffre ci-dessous est une mesure prise puis suivie d’une décision, sans attente d’une remontée de la RAM.

| Moment | RAM libre | F: libre |
| --- | --- | --- |
| Début, 2026-12-12 18:54:27 | 762,9 Mo (781 216 Ko) | 26 776 023 040 octets |
| Avant le lot pytest confirmé sur F: | 2 978,0 Mo (3 049 484 Ko) | copie F:, au-dessus de la réserve |
| Décision LayoutLM, 19:22:10 | 3 323 Mo (3 402 736 Ko) | 26 775 838 720 octets |
| Décision Donut, 19:22:11 | 3 328,1 Mo (3 408 000 Ko) | 26 775 834 624 octets |
| Décision Llama, 19:23:21 | 3 352,5 Mo (3 433 008 Ko) | 26 775 830 528 octets |
| Décision Mistral, 19:23:22 | 3 349,1 Mo (3 429 492 Ko) | 26 775 826 432 octets |
| Fin de contrôle, après les rapports | 3 376,0 Mo (3 456 780 Ko) | 26 775 805 952 octets |

À 3 323 Mo, le seuil LayoutLM (3 500 Mo) n’était pas atteint. Le script Python n’a pas été lancé. Pas de second essai. Donut restait sous 5 500 Mo. Llama restait sous 4 000 Mo. Mistral restait sous 8 000 Mo.

`C:\Users\info\.cache\huggingface` : 2 fichiers, 46 087 octets, avant et après. Blobs Qwen : 5 fichiers, 986 061 892 octets, avant et après. Manifeste `C:\Users\info\.ollama\models\manifests\registry.ollama.ai\library\qwen2.5\1.5b` : 857 octets, horodaté 2026-08-21 11:58:33, avant et après. `F:\idp-models\ollama` est absent. `OLLAMA_MODELS` du processus est vide. Aucun poids écrit sur C: ou D:.

Variables de processus des lanceurs, sans modification machine ni utilisateur : `PIP_CACHE_DIR=F:\pip-cache`, `TEMP=F:\Temp`, `TMP=F:\Temp`, `HF_HOME=F:\idp-models\huggingface`.

## Ce qui a été corrigé dans la copie F:

Le sélecteur par défaut était déjà EasyOCR et `qwen2.5:1.5b`. Trois trous ont été fermés, sans charger de modèle :

- `ai_engine/document_ai/common.py` ne consulte plus le cache Hugging Face du profil utilisateur (`C:\Users\info\.cache`). Un cache n’est regardé que si `HF_HOME` est sur F:.
- `ai_engine/ocr/tesseract_engine.py` ne retient que `F:\Tesseract-OCR\tesseract.exe`, ou un `tesseract` déjà résolu sur F:. Les chemins sous `C:\Program Files` et le profil utilisateur ont été retirés.
- Donut prévoit `F:\idp-models\huggingface\naver-clova-ix-donut-base` en plus de `F:\idp-models\donut`. Les deux dossiers sont vides de `config.json`. Le statut reste `unavailable`, texte vide.

`llama3.2:1b` et `mistral:7b` sont des noms acceptés par le client Ollama. Un tag absent de `ollama list` est refusé, sans pull. Le défaut du pipeline reste `qwen2.5:1.5b`. LayoutLM et Donut ne sont pas importés au chargement du package. PaddleOCR et Tesseract se sélectionnent sans importer `paddle`, `paddleocr` ni `pytesseract`.

## LayoutLM — préparé mais non exécuté

Preuve : `F:\idp-data\results\layoutlm_inference_2026-12-12.json`. `executed` false, `status` blocked, `python_started` false, `from_pretrained_called` false, `text` vide, tokens et logits null.

RAM 3 323 Mo, sous 3 500 Mo. `F:\Intelligent-Document-Processing\scripts\layoutlm_one_page.py` n’a pas été exécuté. Le lanceur est `scripts\launch_layoutlm_one_page.ps1`.

Poids relus, non chargés : `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased\pytorch_model.bin`, 453 093 832 octets, SHA256 `5124EE7A886D80FAD60E357CE9F0686D088E157E07321C218252AC706B58F633`, horodaté 2026-12-10 20:35:17. Les preuves du 10 et du 11 sont inchangées (mêmes tailles, mêmes SHA256, mêmes horodatages).

LayoutLM n’est pas compté comme testé.

## Donut — préparé mais non exécuté

Preuve : `F:\idp-data\results\donut_inference_2026-12-12.json`. `executed` false, `status` blocked, `python_started` false, `weights_downloaded_this_run` false, `text` vide.

RAM 3 328,1 Mo, sous 5 500 Mo. `scripts\donut_one_page.py` n’a pas été exécuté. Le lanceur `scripts\launch_donut_one_page.ps1` ne télécharge pas et n’installe pas `sentencepiece`. Le dossier prévu `F:\idp-models\huggingface\naver-clova-ix-donut-base` n’a pas de `config.json`. `sentencepiece` n’est pas dans `F:\idp-envs\dl\Lib\site-packages`. Aucun paquet installé.

Donut n’est pas compté comme testé.

## Llama et Mistral — préparés mais non exécutés

Preuves : `F:\idp-data\results\llama_inference_2026-12-12.json` et `F:\idp-data\results\mistral_inference_2026-12-12.json`. Les deux ont `executed` false, `ollama_pull` false, `ollama_restarted` false, `text` vide.

`ollama list`, en lecture, après le refus LayoutLM et Donut : seule étiquette `qwen2.5:1.5b`. `llama3.2:1b` absent (RAM 3 352,5 Mo, sous 4 000 Mo, et `OLLAMA_MODELS` vide). `mistral:7b` absent, lancé ensuite, pas en parallèle (RAM 3 349,1 Mo, sous 8 000 Mo). Les scripts `scripts\launch_llama.ps1` et `scripts\launch_mistral.ps1` sortent sans générer de texte quand le tag manque. Ils ne changent pas les variables machine.

La preuve du 11 décembre, `F:\idp-data\results\ollama_llama_mistral_2026-12-11.json`, est inchangée : 1 697 octets, SHA256 `BB6B566CC1D19399FA4C950278B5053BB143AA9EC061BCE24040D4BDF15596D1`.

## Catégories et tests

Les quatre catégories et le grounding ont été revérifiés sur les fixtures déjà en mémoire, sans EasyOCR et sans appel Ollama de génération. `invoice`, `contract`, `form` et `administrative` gardent leur schéma. Le cahier des charges réel reste `unknown`. Une valeur absente du texte OCR est retirée.

Lot lancé depuis `F:\Intelligent-Document-Processing`, interpréteur `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`. Le module importé était `F:\Intelligent-Document-Processing\ai_engine\__init__.py`.

```text
pytest tests/ai/test_paddle_interface.py tests/ai/test_document_ai_availability.py tests/ai/test_heavy_model_guard.py tests/ai/test_local_weights_not_loaded.py tests/ai/test_ollama_model_choice.py tests/ai/test_classification_cues.py tests/ai/test_schemas_grounding.py tests/ai/test_known_ocr_categories.py tests/ai/test_chunk_merge.py -q --tb=short -p no:cacheprovider
```

Résultat : **49 passed**, 0 failed, 3,62 s. Un avertissement pytest sur `CallSpec2`, sans échec. Pas de `from_pretrained`. FUNSD non recalculé. PaddleOCR, EasyOCR, Tesseract et Qwen non relancés en inférence.

## Fichiers écrits ou modifiés

Tous sous F: :

- `ai_engine/document_ai/common.py`
- `ai_engine/document_ai/layoutlm_engine.py`
- `ai_engine/document_ai/donut_engine.py`
- `ai_engine/ocr/tesseract_engine.py`
- `ai_engine/config.py`
- `ai_engine/llm/ollama_client.py`
- `tests/ai/test_paddle_interface.py`
- `tests/ai/test_ollama_model_choice.py`
- `tests/ai/test_local_weights_not_loaded.py`
- `tests/ai/test_heavy_model_guard.py`
- `scripts/layoutlm_one_page.py`
- `scripts/donut_one_page.py`
- `scripts/launch_layoutlm_one_page.ps1`
- `scripts/launch_donut_one_page.ps1`
- `scripts/launch_llama.ps1`
- `scripts/launch_mistral.ps1`
- `F:\idp-data\results\layoutlm_inference_2026-12-12.json`
- `F:\idp-data\results\donut_inference_2026-12-12.json`
- `F:\idp-data\results\llama_inference_2026-12-12.json`
- `F:\idp-data\results\mistral_inference_2026-12-12.json`
- `reports/FINAL_BILAN_AI_DS_12_12_2026.md`
- `reports/CHECKLIST_AI_DS_10_12_2026.md` (section 2026-12-12 ajoutée en fin de fichier)

`backend/`, `frontend/`, Celery, n8n, PostgreSQL et MongoDB n’ont pas été modifiés. Rien n’a été écrit dans `C:\Users\info\Intelligent-Document-Processing`.

## Suite — 19:30 à 19:38, un passage LayoutLM

Nouvelle mesure au début de cette suite : 3 537 Mo (3 621 892 Ko), puis 3 699,8 Mo juste avant le lanceur, puis 3 675,7 Mo dans le lanceur. F: libre 26 775 777 280 octets. Le seuil 3 500 Mo était atteint. Un seul processus Python a été démarré.

Premier appel, 19:32 : `from_pretrained` local a chargé le tokenizer et le modèle, puis l’appel a échoué. `LayoutLMTokenizerFast` de Transformers 4.46 n’accepte pas l’argument `boxes`. Preuve conservée : `F:\idp-data\results\layoutlm_inference_2026-12-12_tokenizer_error.json` (`executed` false, `from_pretrained_called` true). Aucun poids téléchargé. Le cache `C:\Users\info\.cache\huggingface` est resté à 2 fichiers et 46 087 octets.

Le script et l’adaptateur ont été corrigés : le texte est tokenizé, les boîtes de mots sont alignées sur les wordpieces, puis passées au modèle dans `bbox`, comme dans l’exemple de `modeling_layoutlm.py` installé. Pas de second essai tant que ce bug n’était pas corrigé.

Second appel, mesure avant import 3 762,1 Mo (3 852 384 Ko), octets libres avant import 3 885 617 152. Le processus a fini en code 0. Preuve : `F:\idp-data\results\layoutlm_inference_2026-12-12.json`.

- `executed` true, `status` completed, `local_files_only` true, `weights_downloaded_this_run` false
- jeton : `document`
- boîte du mot : `[0, 0, 100, 100]`
- boîtes de tokens réellement envoyées : `[0, 0, 0, 0]`, `[0, 0, 100, 100]`, `[1000, 1000, 1000, 1000]` (CLS, mot, SEP)
- `hidden_state_shape` : `[1, 3, 768]`
- extrait des états cachés : `0.127897`, `0.093732`, `-0.156545`, `-0.165035`
- `logits_shape` null : `microsoft/layoutlm-base-uncased` n’a pas de tête de classification. Aucune logit n’a été inventée.
- `text` vide : ce n’est pas une extraction de champs et pas une lecture de la facture ACME

Le fichier `pytorch_model.bin` est inchangé : 453 093 832 octets, SHA256 `5124EE7A886D80FAD60E357CE9F0686D088E157E07321C218252AC706B58F633`, horodaté 2026-12-10 20:35:17. Les JSON du 10 et du 11 décembre ont les mêmes tailles et les mêmes SHA256 qu’avant ce passage.

Après la fin du processus, la RAM libre était 2 626,1 Mo. Donut (seuil 5 500 Mo, poids absents), Llama (seuil 4 000 Mo, tag absent, `OLLAMA_MODELS` vide) et Mistral (seuil 8 000 Mo) n’ont pas été relancés. Blobs Qwen toujours 986 061 892 octets.

`process_document` accepte maintenant `ocr_engine`. Sans cet argument, EasyOCR reste le moteur. `tesseract` et `paddleocr` sont des choix explicites. Le test qui simule l’extraction ne charge ni EasyOCR, ni Paddle, ni pytesseract.

Lot de non-régression, Python 3.11.9, depuis F:, sans nouvel OCR réel : 72 passed, 1 failed (l’assertion cherchait encore l’appel sans `engine_name`). Après correction de cette assertion, `test_paddle_interface.py` : 9 passed. Les autres fichiers du lot n’ont pas été modifiés ensuite. F: libre après ces écritures : 26 775 769 088 octets, au-dessus de 10 Go.
