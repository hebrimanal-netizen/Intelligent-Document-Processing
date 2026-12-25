# Checklist IA et data science — 2026-12-10

Statuts de ce jour. Le tableau de `reports/CDC_CONFORMITE.md` mélange des lignes antérieures (PaddleOCR et Tesseract « n’ont pas lu ») avec une section Tesseract datée du 2026-12-08. Ce fichier ne remplace pas ce tableau : il donne l’état au 2026-12-10. Quatre catégories, plus `unknown`. Le cahier des charges réel reste `unknown`.

| Technologie | Statut | Preuve |
| --- | --- | --- |
| Prétraitement | partiellement testé | `tests/ai/test_preprocessing.py`, inclus dans le lot unitaire du 2026-12-10. Le pipeline prépare les pages avant EasyOCR. Le score FUNSD ci-dessous est calculé sur les pixels d’origine. |
| EasyOCR | testé | Défaut anglais. Facture : `tests/ai/real_invoice_png.json`. FUNSD 50 images : `tests/ai/funsd_test50_original_pixels.json`. Le français n’est pas un réglage de production. |
| Tesseract | partiellement testé | Deux fixtures, `tests/ai/tesseract_ocr_compare.json` (facture anglaise et note française, 2026-12-08). Le défaut du pipeline reste EasyOCR. |
| PaddleOCR | partiellement testé | Une fixture, `tests/ai/paddle_invoice_2026-12-10.json` : `executed` true, `comparison.exact_match` true, même texte qu’EasyOCR sur cette page. Exécution dans `F:\idp-envs\paddle`. Le Python du projet n’a pas `paddleocr`. Pas de français Paddle. Pas de score FUNSD Paddle. |
| LayoutLM | bloqué | Jamais exécuté. Poids absents. `document_analysis.status` = `not_run`. |
| Donut | bloqué | Jamais exécuté. Poids absents. |
| Qwen | testé | Défaut `qwen2.5:1.5b`. Facture : `tests/ai/real_invoice_default_qwen.json`. Seule étiquette Ollama installée. Pas de nouvel appel le 2026-12-10. |
| Llama | bloqué | Jamais exécuté. Étiquette absente. Aucun `ollama pull`. |
| Mistral | bloqué | Jamais exécuté. Étiquette absente. Aucun `ollama pull`. |
| Classification, 4 catégories | partiellement testé | Fixtures du projet : facture, contrat, formulaire, administratif (`tests/ai/real_invoice_after_classifier.json`, `real_generated_contract_after_classifier.json`, `real_generated_form_after_classifier.json`, `real_generated_administrative_after_classifier.json`). Cahier des charges réel et mémo : `unknown`. |
| Extraction | partiellement testé | Qwen sur la facture ACME et les fixtures du projet. Pas de corpus public. |
| JSON et grounding | testé | `tests/ai/test_schemas_grounding.py`, `tests/ai/test_empty_invoice_outcome.py`. Champ absent du texte OCR : `null`. |
| FUNSD | testé | EasyOCR, pixels d’origine, 50 images de test. CER 0.5569094704946305, WER 0.7694541964481126. Non recalculé le 2026-12-10. Pas de score LLM, LayoutLM, Donut ni Paddle sur ce jeu. |
| Évaluation, 4 catégories | partiellement testé | Les quatre types sont ceux des fixtures du projet. Pas de score de corpus public pour le contrat, le formulaire ou l’administratif. |

Contrôle du sélecteur, le 2026-12-10, sans charger de modèle : `pytest tests/ai/test_paddle_interface.py tests/ai/test_ocr_language.py tests/ai/test_heavy_model_guard.py` — 16 passed. Lot unitaire rapide déjà connu, après modification de `ai_engine/ocr/paddle_ocr_engine.py` — 65 passed. Détail : `reports/FINAL_BILAN_AI_DS_10_12_2026.md`, section « Sélecteur optionnel — 2026-12-10 ».

## Reprise LayoutLM — 2026-12-10, soir

Racine : `C:\Users\info\Intelligent-Document-Processing`. F: contient les données et la sauvegarde `F:\idp-backup\ai-before-funsd`, pas le projet courant. RAM début 4371,2 Mo. RAM juste avant l’import 3099,7 Mo : import refusé, pas de second essai. RAM fin 3152,3 Mo. F: fin 44 764 925 952 octets, au-dessus de 10 Go. C: fin 13 372 440 576 octets.

| Technologie | Statut après cette reprise | Preuve |
| --- | --- | --- |
| LayoutLM | bloqué | Poids présents, non chargés : `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased\pytorch_model.bin` (453 093 832 octets). `F:\idp-data\results\layoutlm_one_page_2026-12-10.json` : `executed` false. Pas de tokens, boîtes ni logits. |
| Donut | bloqué | Non lancé. Seuil 5500 Mo. |
| Llama | bloqué | Non lancé. Aucun `ollama pull`. |
| Mistral | bloqué | Non lancé. Seuil 8000 Mo. |
| PaddleOCR | partiellement testé | Inchangé. Une fixture, `tests/ai/paddle_invoice_2026-12-10.json`. |
| EasyOCR + Qwen | inchangé | Défaut anglais et `qwen2.5:1.5b`. |

Tests de cette reprise, sans modèle : `pytest tests/ai/test_document_ai_availability.py tests/ai/test_heavy_model_guard.py` — 9 passed, 0 failed. FUNSD non recalculé.

## Reprise — 2026-12-11

Racine de travail : `F:\Intelligent-Document-Processing`. Le bilan du jour est `reports/FINAL_BILAN_AI_DS_11_12_2026.md`. Les statuts des sections du 2026-12-10 ci-dessus ne sont pas réécrits. RAM début 1758,5 Mo. RAM juste avant l’import LayoutLM 1582,9 Mo : import refusé. F: à cette mesure 42 575 663 104 octets, au-dessus de 10 Go.

| Technologie | Statut le 2026-12-11 | Preuve |
| --- | --- | --- |
| LayoutLM | bloqué | Inférence non exécutée (`executed` false). `F:\idp-data\results\layoutlm_inference_2026-12-11.json`. Poids présents, non chargés : `pytorch_model.bin` 453 093 832 octets. La preuve `layoutlm_one_page_2026-12-10.json` est inchangée (1 141 octets). |
| Donut | bloqué | `F:\idp-data\results\donut_inference_2026-12-11.json` : `executed` false. RAM 1589,8 Mo, sous 5500 Mo. Poids non téléchargés. |
| Llama | bloqué | Aucun `ollama pull`. RAM 1586,6 Mo, sous 4000 Mo. `OLLAMA_MODELS` vide. Blobs Qwen toujours dans `C:\Users\info\.ollama\models`. `F:\idp-models\ollama` absent. |
| Mistral | bloqué | Aucun `ollama pull`. RAM 1586,6 Mo, sous 8000 Mo. Même contrainte de dossier Ollama. |
| PaddleOCR | inchangé, partiellement testé | Fixture du 2026-12-10 non relancée. |
| EasyOCR + Qwen | inchangé | Défaut anglais et `qwen2.5:1.5b`. Qwen non réécrit, Ollama non redémarré. |
| FUNSD | inchangé | CER 0.5569094704946305, WER 0.7694541964481126. Non recalculé. |

Test de cette reprise, sans `from_pretrained` : `pytest tests/ai/test_local_weights_not_loaded.py` — 3 passed, 0 failed. Les 16 tests déjà verts n’ont pas été relancés. LayoutLM n’est pas marqué testé : l’inférence n’a pas réussi.

## Reprise — 2026-12-12

Racine de travail : `F:\Intelligent-Document-Processing`. Le bilan du jour est `reports/FINAL_BILAN_AI_DS_12_12_2026.md`. Les sections du 10 et du 11 décembre ci-dessus ne sont pas réécrites. RAM début 762,9 Mo (781 216 Ko). F: début 26 776 023 040 octets. RAM juste avant LayoutLM 3 323 Mo (3 402 736 Ko) : import refusé, script Python non démarré. F: à cette mesure 26 775 838 720 octets, au-dessus de 10 Go. F: fin, après les rapports, 26 775 805 952 octets.

| Technologie | Statut le 2026-12-12 | Preuve |
| --- | --- | --- |
| LayoutLM | préparé mais non exécuté | `F:\idp-data\results\layoutlm_inference_2026-12-12.json` : `executed` false, `python_started` false, `from_pretrained_called` false. RAM 3 323 Mo, sous 3 500 Mo. Poids non chargés : `pytorch_model.bin` 453 093 832 octets. Lanceur `scripts/launch_layoutlm_one_page.ps1`. Les preuves du 10 et du 11 sont inchangées. |
| Donut | préparé mais non exécuté | `F:\idp-data\results\donut_inference_2026-12-12.json` : `executed` false. RAM 3 328,1 Mo, sous 5 500 Mo. Poids non téléchargés. Chemin prévu `F:\idp-models\huggingface\naver-clova-ix-donut-base`. Lanceur `scripts/launch_donut_one_page.ps1`. |
| Llama | préparé mais non exécuté | `F:\idp-data\results\llama_inference_2026-12-12.json` : `executed` false, `ollama_pull` false. Tag `llama3.2:1b` absent de `ollama list`. RAM 3 352,5 Mo, sous 4 000 Mo. `OLLAMA_MODELS` vide. Lanceur `scripts/launch_llama.ps1`. Qwen reste le défaut. |
| Mistral | préparé mais non exécuté | `F:\idp-data\results\mistral_inference_2026-12-12.json` : `executed` false, `ollama_pull` false. Tag `mistral:7b` absent. RAM 3 349,1 Mo, sous 8 000 Mo. Lancé après Llama, pas en parallèle. Lanceur `scripts/launch_mistral.ps1`. |
| PaddleOCR | inchangé, partiellement testé | Fixture du 2026-12-10 non relancée. `tests/ai/paddle_invoice_2026-12-10.json`, `executed` true. |
| Tesseract | inchangé, partiellement testé | Comparatif du 2026-12-08 non relancé. Le binaire retenu par le code est `F:\Tesseract-OCR\tesseract.exe`. |
| EasyOCR + Qwen | inchangé, testé auparavant | Défaut anglais et `qwen2.5:1.5b`. Qwen non réécrit. Ollama non redémarré. `ollama list` : seule étiquette `qwen2.5:1.5b`. Blobs restés à 986 061 892 octets. |
| Classification, 4 catégories | partiellement testé | `test_known_ocr_categories.py` et `test_schemas_grounding.py` relancés sans EasyOCR ni Ollama. Incertain = `unknown`. |
| FUNSD | inchangé, testé auparavant | CER 0.5569094704946305, WER 0.7694541964481126. Non recalculé. |

Lot unitaire du 2026-12-12, depuis F:, Python 3.11.9, sans modèle : **49 passed**, 0 failed, 3,62 s. À ce moment-là, LayoutLM, Donut, Llama et Mistral n’avaient pas `executed` true.

## Suite — 2026-12-12, 19:38

RAM au lancement LayoutLM : 3 762,1 Mo, au-dessus de 3 500 Mo. Un passage a réussi après correction de l’appel tokenizer. Donut, Llama et Mistral n’ont pas été relancés : après le processus, la RAM libre était 2 626,1 Mo.

| Technologie | Statut après 19:38 | Preuve |
| --- | --- | --- |
| LayoutLM | testé, un passage local | `F:\idp-data\results\layoutlm_inference_2026-12-12.json` : `executed` true, `hidden_state_shape` `[1, 3, 768]`, extrait `0.127897, 0.093732, -0.156545, -0.165035`. Logits null : le checkpoint de base n’a pas de tête de classification. Jeton sonde `document`, pas la facture ACME. `text` vide. |
| Donut | préparé mais non exécuté | Seuil 5 500 Mo non atteint après LayoutLM. Poids absents. Pas de téléchargement. |
| Llama | préparé mais non exécuté | Tag absent, `OLLAMA_MODELS` vide, RAM retombée sous 4 000 Mo. Pas de pull. |
| Mistral | préparé mais non exécuté | Tag absent, RAM sous 8 000 Mo. Pas de pull. |
| EasyOCR, Paddle, Tesseract, Qwen | inchangés | Défaut EasyOCR anglais et `qwen2.5:1.5b`. `process_document(..., ocr_engine=None)` reste sur EasyOCR. Blobs Qwen 986 061 892 octets. |

Non-régression après le correctif d’assertion : `test_paddle_interface.py` 9 passed. Le lot élargi précédent : 72 passed, 1 failed, puis ce fichier corrigé.

## Reprise — 2026-12-16

Racine de travail : `F:\Intelligent-Document-Processing`. Le bilan du jour est `reports/FINAL_BILAN_AI_DS_16_12_2026.md`. Les sections du 10, du 11 et du 12 décembre ci-dessus ne sont pas réécrites. Les commandes ont utilisé des chemins absolus F:. Répertoire du shell de test : `F:\Intelligent-Document-Processing`. Python 3.11.9. RAM début 1 634,5 Mo (1 673 776 Ko), sous 3 500 Mo : aucun modèle chargé. F: début 22 004 699 136 octets, après les écritures 22 004 674 560 octets, au-dessus de 10 Go.

| Technologie | Statut le 2026-12-16 | Preuve |
| --- | --- | --- |
| LayoutLM | préparé, non exécuté cette session | RAM 1 634,5 Mo. Lanceur non démarré. Pas de JSON du 16 décembre. `layoutlm_inference_2026-12-12.json` inchangé (1 332 octets, 2026-12-12 19:38:32). Poids non rechargés : 453 093 832 octets. |
| Donut | préparé, non exécuté | Seuil 5 500 Mo. Dossier `F:\idp-models\huggingface\naver-clova-ix-donut-base` absent. Pas de téléchargement. |
| Llama | préparé, non exécuté | Lanceur non démarré. Pas de pull. `OLLAMA_MODELS` vide. `F:\idp-models\ollama` absent. |
| Mistral | préparé, non exécuté | Lanceur non démarré. Pas de pull. Même contrainte de dossier et de RAM. |
| PaddleOCR | inchangé, partiellement testé | Fixture du 2026-12-10 non relancée. Le code explicite pointe vers `F:\idp-models\paddleocr` au lieu de `~/.paddleocr`. |
| Tesseract | inchangé, partiellement testé | Comparatif non relancé. Binaire toujours `F:\Tesseract-OCR\tesseract.exe`. |
| EasyOCR + Qwen | inchangé, testés auparavant | Défaut anglais et `qwen2.5:1.5b`. Pas de nouvelle inférence. Le réseau utilisateur EasyOCR reste sous le dossier de modèles sur F:. |
| FUNSD | inchangé | CER 0.5569094704946305, WER 0.7694541964481126. Non recalculé. |

Lot du 2026-12-16, depuis F:, Python 3.11.9, sans modèle : **53 passed**, 0 failed, 15,14 s. LayoutLM, Donut, Llama et Mistral ne sont pas comptés comme testés aujourd’hui.

## Reprise — 2026-12-18

Détail : `reports/FINAL_BILAN_AI_DS_18_12_2026.md`. SHA256 Qwen identiques (manifeste `65EC06548149B04C096A120E4A6DA9D4017EA809C91734EA5631E89F96DDC57B`, blob `183715C435899236895DA3869489CC30AC241476B4971A20285B1A462818A5B4`). `ollama list` montre `qwen2.5:1.5b`. Dossier réel : `F:\idp-models\ollama`. F: libre 21 017 784 320 octets.

| Technologie | Statut le 2026-12-18 | Preuve |
| --- | --- | --- |
| LayoutLM | preuve du 12/12 conservée | JSON lu, `executed` true, non réécrit (1 332 octets, 2026-12-12 19:38:32). |
| Llama | non lancé | RAM 2 370,5 Mo, sous 4 000 Mo. Pas de pull. |
| Donut | non lancé | RAM 2 309,2 Mo, sous 5 500 Mo. Poids absents. Pas de téléchargement. |
| Mistral | non lancé | RAM 2 317,2 Mo, sous 8 000 Mo. Pas de pull. |
| Qwen | listé depuis F: | Copie vérifiée, original C: conservé. Pas de nouvelle inférence. |

Aucun code modifié. Tests du 16 décembre non relancés. Llama, Donut et Mistral ne sont pas comptés comme testés.
