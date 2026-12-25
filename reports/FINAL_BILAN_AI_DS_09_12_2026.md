# Bilan IA et data science — 9 décembre 2026

Contrôle et travail léger du 9 décembre 2026. Aucun modèle lourd n’a été téléchargé ni chargé. Les JSON de résultats déjà présents n’ont pas été réécrits. Le score FUNSD des 50 images de test n’a pas été recalculé : CER 0.5569094704946305, WER 0.7694541964481126 (`tests/ai/funsd_test50_original_pixels.json`).

Statuts utilisés : terminé et testé, partiellement terminé, non implémenté, bloqué.

## Mesures

Mémoire physique libre, `Win32_OperatingSystem.FreePhysicalMemory`. Total visible : 16024,3 Mo.

| Moment | RAM libre | F: libre | C: libre |
| --- | --- | --- | --- |
| Début, avant tout chargement | 1690,7 Mo (1 731 292 Ko) | 47 984 058 368 octets (44,69 Go) | 10 645 422 080 octets (9,91 Go) |
| Fin, après les tests unitaires | 3034,4 Mo (3 107 184 Ko) | 47 931 580 416 octets (44,64 Go) | 9 453 744 128 octets (8,80 Go) |

Les deux mesures de RAM sont sous 3500 Mo. Le plan d’exécution interdit alors PaddleOCR, LayoutLM, Donut, Llama et Mistral. F: reste au-dessus de la réserve de 10 Go. Le blocage de ces cinq technologies est la RAM, pas le disque F:.

Aucun wheel Paddle, aucun poids Hugging Face et aucun `ollama pull` n’ont été écrits. `OLLAMA_MODELS` est vide dans le processus. Les modèles Ollama déjà là sont dans `C:\Users\info\.ollama\models`. Le serveur répond sur `127.0.0.1:11434` et ne liste que `qwen2.5:1.5b` (986 061 892 octets). Le rediriger vers `F:\idp-models\ollama` demanderait un redémarrage du service. Ce redémarrage n’a pas été fait : la RAM est sous le seuil, et un pull écrirait sur C: si le service garde son dossier actuel.

Python utilisé : 3.11.9, `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`. Torch n’a pas été réinstallé. Pas de LLM cloud. Pas de GPU.

## Tâches terminées

- Lecture du pipeline existant (`process_document`, OCR, document AI, LLM, extraction, validation) et des preuves dans `tests/ai`.
- Garde-fous ajoutés avant tout import lourd : PaddleOCR et LayoutLM refusent en dessous de 3500 Mo de RAM physique libre ; Donut refuse en dessous de 5500 Mo. Le refus renvoie `unavailable` / `not_run`, sans texte inventé.
- LayoutLM n’est appelé par `analyze_document` que si l’inspection dit `ready` et que des jetons OCR réels sont fournis. Aujourd’hui l’inspection dit `unavailable` (paquet `transformers` absent, poids absents).
- Donut reste hors chargement dans le pipeline : le runner actuel ne produit pas le texte d’une page. Aucune phrase n’est inventée à sa place.
- Le chercheur Tesseract voit `F:\Tesseract-OCR\tesseract.exe`. Le PATH global n’a pas été modifié. Le comparatif OCR déjà complet n’a pas été relancé.
- Vérification des quatre catégories sur les JSON déjà présents, sans EasyOCR et sans Ollama.
- Pytest unitaire rapide : 59 passed. Voir la section des tests.
- Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`.

## Technologies installées et exécutées

| Technologie | Statut | Ce qui a vraiment tourné |
| --- | --- | --- |
| EasyOCR anglais | Partiellement terminé | Déjà exécuté avant cette session. Preuves conservées. Pas relancé aujourd’hui. Le français n’est pas prêt pour la production. |
| Tesseract 5.5.3 | Partiellement terminé | Déjà exécuté le 2026-12-08 sur deux fixtures. Aujourd’hui : le test unitaire confirme le binaire `F:\Tesseract-OCR\tesseract.exe`, sans nouvelle lecture OCR. |
| Qwen `qwen2.5:1.5b` | Terminé et testé | Déjà exécuté sur la facture ACME. Seule étiquette Ollama installée. Pas de nouvel appel aujourd’hui. |
| PaddleOCR | Bloqué | Paquet absent (`find_spec` faux). Interface et garde RAM seulement. Aucun texte Paddle. |
| LayoutLM | Bloqué | `transformers` absent. `F:\idp-models\layoutlm` absent. Poids attendus : 453 093 832 octets. Aucun passage. |
| Donut | Bloqué | Mêmes absences. Poids attendus : 809 168 699 octets. Seuil de chargement : 5500 Mo. Aucun passage. |
| Llama `llama3.2:1b` | Bloqué | Étiquette absente. Non tirée. |
| Mistral `mistral:7b` | Bloqué | Étiquette absente. Non tirée. Seuil de cette session : plus de 8000 Mo libres au moment du chargement. |

Une classe ou une interface n’est pas comptée comme une exécution.

## Résultats de tests

Commande, le 9 décembre 2026 :

```text
C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe -m pytest
  tests/ai/test_ollama_model_choice.py
  tests/ai/test_classification_cues.py
  tests/ai/test_chunk_merge.py
  tests/ai/test_empty_invoice_outcome.py
  tests/ai/test_ocr_language.py
  tests/ai/test_max_pages.py
  tests/ai/test_metrics.py
  tests/ai/test_tesseract_engine.py
  tests/ai/test_document_ai_availability.py
  tests/ai/test_schemas_grounding.py
  tests/ai/test_paddle_interface.py
  tests/ai/test_cleaning.py
  tests/ai/test_preprocessing.py
  tests/ai/test_known_ocr_categories.py
  tests/ai/test_heavy_model_guard.py
  -q --tb=line
```

Résultat : **59 passed**, 0 failed, en 2,56 s. Un avertissement pytest sur `CallSpec2` ne concerne pas le pipeline.

Hors de ce lot, volontairement : tests réels EasyOCR+Qwen de plusieurs minutes, FUNSD, et `test_latin_sample_ocr.py`. Leurs JSON existants restent la preuve.

Catégories relues sur le texte OCR déjà stocké, sans recharger EasyOCR :

| Fichier | Type final | Moteur OCR du JSON | Document AI | Statut |
| --- | --- | --- | --- | --- |
| `tests/ai/real_invoice_after_classifier.json` | invoice | easyocr | not_run | partial |
| `tests/ai/real_generated_contract_after_classifier.json` | contract | easyocr | not_run | partial |
| `tests/ai/real_generated_form_after_classifier.json` | form | easyocr | not_run | partial |
| `tests/ai/real_generated_administrative_after_classifier.json` | administrative | easyocr | not_run | partial |
| `tests/ai/real_cdc_classification_after.json` | unknown | easyocr | not_run | partial |
| `tests/ai/real_unknown_mention_memo.json` | unknown | easyocr | not_run | — |

Le cahier des charges réel reste `unknown`. Le modèle avait répondu `contract`. Il n’a pas été forcé en `administrative`. Le mémo qui cite des factures reste `unknown`. Quatre catégories seulement, plus `unknown`. Les PDF contrat, formulaire et administratif sont des fixtures générées du projet : ce n’est pas un score de corpus public.

Facture ACME déjà extraite (`tests/ai/real_invoice_default_qwen.json` et `tests/ai/real_invoice_after_classifier.json`) : fournisseur ACME SA, numéro FAC-001, date 2026-12-05, `due_date` null, 10000 / 2000 / 12000, EUR. Document AI `not_run`, donc statut `partial`.

Sur le contrat généré, `important_information` vaut `thirty days notice:` alors que l’OCR sépare `thirty` et `days notice:` par un saut de ligne. La clé est absente de `field_evidence`, parce que l’extrait exige la chaîne contiguë. Les autres champs gardés ont un extrait. Ce JSON n’a pas été réécrit.

## Exigences du CDC satisfaites

- LLM local par défaut : `qwen2.5:1.5b` via Ollama sur `127.0.0.1:11434`. Pas de cloud. Preuve : `tests/ai/real_invoice_default_qwen.json`.
- Lecture OCR anglaise de la facture ACME par EasyOCR, et comparaison déjà faite avec Tesseract sur deux fixtures (`tests/ai/tesseract_ocr_compare.json`).
- Quatre schémas : facture, contrat, formulaire, document administratif. Champs absents à null. Valeurs gardées ancrées dans l’OCR, avec `field_evidence` pour les champs dont la chaîne est contiguë.
- Entrée publique inchangée : `process_document(file_path: str)`.
- Document AI non exécuté : le pipeline reste `partial`.
- FUNSD : 149 images d’entraînement et 50 de test. Le score officiel des 50 images de test, pixels d’origine, est celui cité en tête. `full_dataset_computed` n’est pas devenu vrai.

## Exigences partielles

- EasyOCR : l’anglais a lu la facture, les fixtures et FUNSD. Le passage français déjà enregistré n’est pas une validation générale. Le français n’est pas prêt pour la production.
- Tesseract : deux fixtures du projet, pas un jeu public. Le moteur est sélectionnable ; le défaut reste EasyOCR.
- Quatre catégories : démontrées sur les fixtures du projet et sur la facture ACME. Aucun corpus public de contrats, formulaires ou documents administratifs n’a été scoré.
- Extraction Qwen : la facture ACME est ancrée. Le cahier des charges réel n’a aucun champ extrait (`extracted_data` vide).
- Évaluation OCR : le score FUNSD 50 images existe. Il n’y a pas de score LLM sur ces 50 images, ni de score OCR des 149 images d’entraînement.
- Structuration : JSON par schéma. Pas de sortie LayoutLM ni Donut.

## Blocages

Les cinq technologies ci-dessous sont bloquées par la RAM mesurée, pas par un refus d’autorisation. Début : 1690,7 Mo libres. Fin : 3034,4 Mo libres. Seuil pour ouvrir un chargement : 3500 Mo. Elles n’ont pas été téléchargées « pour plus tard ».

| Technologie | Mesure qui bloque | État des fichiers |
| --- | --- | --- |
| PaddleOCR | RAM libre 1690,7 Mo puis 3034,4 Mo, les deux sous 3500 Mo | `paddleocr` non importable. Wheel prévu : paddlepaddle 2.6.2, 81 108 282 octets, plus paddleocr 2.8.1. Non installé. |
| LayoutLM | Même RAM, sous 3500 Mo | `transformers` absent. `pytorch_model.bin` 453 093 832 octets absent. `F:\idp-models\layoutlm` absent. |
| Donut | RAM sous 5500 Mo (et déjà sous 3500 Mo) | `pytorch_model.bin` 809 168 699 octets absent. `F:\idp-models\donut` absent. |
| Llama `llama3.2:1b` | RAM sous 3500 Mo au moment où un chargement serait décidé. Fichier publié d’environ 1,3 Go. | Étiquette absente de `/api/tags`. `OLLAMA_MODELS` vide. Le service ignore une variable posée après coup. `F:\idp-models\ollama` n’existe pas. Un pull sans redémarrage écrirait dans `C:\Users\info\.ollama\models`. Non tiré. |
| Mistral `mistral:7b` | RAM très en dessous de 8000 Mo. Fichier publié d’environ 4,4 Go. | Même blocage Ollama que Llama. Non tiré. |

F: avait 44,69 Go libres au début et 44,64 Go à la fin. La réserve de 10 Go après téléchargement était tenable pour un seul de ces fichiers. Le téléchargement n’a pas été lancé, parce que la RAM ne permet pas de charger le modèle ensuite.

C: est passé de 9,91 Go à 8,80 Go libres pendant la session. Ce bilan n’a pas écrit de modèle sur C:.

`F:\idp-envs` et `F:\idp-cache` n’ont pas été créés : ils serviraient une installation qui n’a pas eu lieu.

## Fichiers de preuve

Preuves antérieures, non écrasées :

- `tests/ai/real_invoice_default_qwen.json`
- `tests/ai/real_invoice_after_classifier.json`
- `tests/ai/real_invoice_png_after_classifier.json`
- `tests/ai/real_generated_contract_after_classifier.json`
- `tests/ai/real_generated_form_after_classifier.json`
- `tests/ai/real_generated_administrative_after_classifier.json`
- `tests/ai/real_cdc_classification_after.json`
- `tests/ai/real_unknown_mention_memo.json`
- `tests/ai/tesseract_ocr_compare.json`
- `tests/ai/funsd_test50_original_pixels.json`
- `tests/ai/last_real_run.json` et les autres `real_*.json` / `funsd_*.json` déjà présents

Preuve nouvelle de cette session :

- Tests : `tests/ai/test_known_ocr_categories.py`, `tests/ai/test_heavy_model_guard.py`
- Code : garde RAM dans `ai_engine/system_probe.py`, `ai_engine/ocr/paddle_ocr_engine.py`, `ai_engine/document_ai/layoutlm_engine.py`, `ai_engine/document_ai/donut_engine.py`, branchement conditionnel dans `ai_engine/document_ai/document_ai_service.py`, chemin `F:\Tesseract-OCR` dans `ai_engine/ocr/tesseract_engine.py`
- Ce rapport : `reports/FINAL_BILAN_AI_DS_09_12_2026.md`

Il n’y a pas de nouveau JSON d’inférence Paddle, LayoutLM, Donut, Llama ou Mistral : ces processus n’ont pas produit de sortie.
