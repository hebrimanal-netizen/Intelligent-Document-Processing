# Tests IA

Interpréteur : `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`  
Répertoire : `C:\Users\info\Intelligent-Document-Processing`

## Avant les derniers correctifs

```text
python -m pytest tests/ai/test_preprocessing.py tests/ai/test_cleaning.py tests/ai/test_paddle_interface.py tests/ai/test_schemas_grounding.py tests/ai/test_metrics.py tests/ai/test_document_ai_availability.py tests/ai/test_tesseract_engine.py tests/ai/test_funsd_loader.py tests/ai/test_empty_invoice_outcome.py -q --tb=line
```

Résultat : **21 passed, 1 warning, 3.39s**.

## Après les correctifs de plafond de pages et de facture vide

```text
python -m pytest tests/ai/test_preprocessing.py tests/ai/test_cleaning.py tests/ai/test_paddle_interface.py tests/ai/test_schemas_grounding.py tests/ai/test_metrics.py tests/ai/test_document_ai_availability.py tests/ai/test_tesseract_engine.py tests/ai/test_funsd_loader.py tests/ai/test_empty_invoice_outcome.py tests/ai/test_max_pages.py -q --tb=line
```

Après la règle « facture seulement si le mot entier invoice ou facture est dans l’OCR » : **34 passed, 1 warning, 3.09s**. Le test ajouté est dans `tests/ai/test_empty_invoice_outcome.py`.

Le passage précédent, avant ce test, avait donné **33 passed, 1 warning, 4.32s**. La commande ajoute `tests/ai/test_chunk_merge.py`, `tests/ai/test_ocr_language.py` et `tests/ai/test_funsd_validation_split.py`.

Avant ce passage, la même base sans ces trois fichiers avait donné **26 passed, 1 warning, 2.48s**.

Ancien résultat de la commande à 10 fichiers, conservé : **26 passed, 1 warning, 3.23s**.

`tests/ai/test_max_pages.py` vérifie une valeur omise (défaut 11), `abc`, `0`, `-2`, et un PDF de 3 pages limité à 2 pages. La limite 0 ne rend aucune page.

`tests/ai/test_empty_invoice_outcome.py` sépare l’OCR vide, le JSON invalide du modèle, et la facture dont tous les champs restent null. Aucun de ces cas n’invente de valeur. La facture avec un champ ancré n’est pas modifiée.

## OCR réel anglais et français

```text
python -m pytest tests/ai/test_latin_sample_ocr.py -q --tb=short --capture=no
```

Résultat : **1 passed, 11 warnings, 104.80s**.

Texte anglais de `tests/ai/fixtures/sample_invoice.pdf` :

```text
INVOICE
Supplier: ACME SA
Invoice number: FAC-001
Invoice date: 2026-12-05
Total before tax: 10000
Tax amount: 2000
Total including tax: 12000
Currency: EUR
```

Texte latin de `tests/ai/fixtures/generated_french_note.pdf` (fixture du projet, pas un jeu public) :

```text
PROJECT-GENERATED FIXTURE
NOT A PUBLIC DATASET
NOTE FRANÇAISE
Client: Société Générale
Date: 2026-12-07
Montant: 1234,50 EUR
Objet: réception du matériel déjà livré.
```

Les accents `Ç`, `é`, `è` et `à` sont présents. Fichier : `tests/ai/latin_sample_ocr.json`. MD5 de `latin_g2.pth` : `469869130aad1a34e8f9086f4262bc59`.

Le cahier des charges n’a pas été relu dans ce passage. Les textes déjà produits restent `tests/ai/cdc_ocr_english.txt` et `tests/ai/cdc_ocr_french_latin.txt` (11 pages chacun, SHA-256 différents). Extrait latin de la page 1, déjà enregistré : `déclenchement` et `référence`, là où l’anglais a `declenchement` et `reterence`.

## Régression facture et trois autres types

```text
python -m pytest tests/ai/test_real_invoice.py -q --tb=line --capture=no
```

Résultat après le découpage par pages : **1 passed, 7 warnings, 70.58s**. `tests/ai/last_real_run.json` : type `invoice`, statut `partial`, ACME SA, FAC-001, 2026-12-05, due_date null, 10000, 2000, 12000, EUR. La facture tient sur une page, donc un seul appel LLM.

Le cahier des charges a été relu en anglais avec 11 morceaux :

```text
python tests/ai/run_cdc_chunked.py
```

Sortie : `tests/ai/real_cdc_chunked.json`. 11 pages, 14 051 caractères, statut `partial`. Le modèle a encore dit `invoice`. Les champs gardés sont ancrés. `Intelligent Document Processing` vient des pages 2 à 11, pas de la page 1. `EUR` vient de la page 1. Aucun conflit entre morceaux n’a été enregistré. La classification reste tronquée à 4 000 caractères. Le français du cahier des charges n’a pas été relancé dans ce passage.

```text
python -m pytest tests/ai/test_real_other_documents.py -q --tb=line --capture=no
```

Résultat : **4 passed, 22 warnings, 219.34s**.

| Fichier | Type | Statut | Extrait ancré |
| --- | --- | --- | --- |
| `tests/ai/real_invoice_png.json` | invoice | partial | même facture, rendu PNG |
| `tests/ai/real_generated_contract.json` | contract | partial | Service Agreement |
| `tests/ai/real_generated_form.json` | form | partial | Leave Request |
| `tests/ai/real_generated_administrative.json` | administrative | partial | Residence Certificate, ADM-7781 |

Aucune correction de prompt n’a été nécessaire : ces quatre passages n’ont pas échoué.

## FUNSD, langue, morceaux

Avant les changements de ce passage, la commande unitaire précédente a donné **26 passed, 1 warning, 2.48s**.

Nouveaux tests, sans OCR de jeu :

```text
python -m pytest tests/ai/test_chunk_merge.py tests/ai/test_ocr_language.py tests/ai/test_funsd_validation_split.py tests/ai/test_metrics.py -q --tb=short
```

Résultat : **10 passed, 1 warning, 0.66s**.

Le rescore FUNSD n’est pas un test simulé. Commande :

```text
python tests/ai/run_funsd_original_pixels.py
```

Elle a écrit `tests/ai/funsd_test_slice15_original_pixels.json` sans remplacer `tests/ai/funsd_test_subset_scores.json`. Les moyennes sont dans `reports/FUNSD_OCR_DIAGNOSIS.md`.

## FUNSD OCR

Le score des cinq images de test a été calculé plus tôt dans le même travail : **1 passed, 7 warnings, 236.37s** pour `tests/ai/test_funsd_ocr_subset.py`. Il n’a pas été relancé ici. Les nombres restent dans `reports/FUNSD_DATASET_REPORT.md`.

## Règle facture, jeu FUNSD complet, cahier des charges

Commande unitaire après l’ajout du cas « chaînes ancrées mais mot facture absent » dans `tests/ai/test_empty_invoice_outcome.py` :

```text
python -m pytest tests/ai/test_preprocessing.py tests/ai/test_cleaning.py tests/ai/test_paddle_interface.py tests/ai/test_schemas_grounding.py tests/ai/test_metrics.py tests/ai/test_document_ai_availability.py tests/ai/test_tesseract_engine.py tests/ai/test_funsd_loader.py tests/ai/test_empty_invoice_outcome.py tests/ai/test_max_pages.py tests/ai/test_chunk_merge.py tests/ai/test_ocr_language.py tests/ai/test_funsd_validation_split.py -q --tb=line
```

Résultat : **34 passed, 1 warning, 3.09s**.

Facture fixture, relancée après la même règle :

```text
python -m pytest tests/ai/test_real_invoice.py -q --tb=line --capture=no
```

Résultat : **1 passed, 7 warnings, 81.56s**. `tests/ai/last_real_run.json` reste `invoice`, statut `partial`, ACME SA, FAC-001, 2026-12-05, due_date null, 10000, 2000, 12000, EUR.

Les 50 images officielles de test, pixels d’origine, sans changer la métrique :

```text
python tests/ai/run_funsd_test50_original_pixels.py
```

Sortie : `tests/ai/funsd_test50_original_pixels.json`. Code de sortie 0, 1 278 069 ms. CER 0.5569094704946305, WER 0.7694541964481126. `tests/ai/funsd_test_subset_scores.json` et `tests/ai/funsd_test_slice15_original_pixels.json` n’ont pas été réécrits.

Cahier des charges, après la règle, EasyOCR fermé avant Ollama :

```text
python tests/ai/run_cdc_not_invoice.py
```

Sortie nouvelle : `tests/ai/real_cdc_not_invoice.json`. Code de sortie 0, 766 139 ms. SHA-256 du PDF inchangé : `956a61d5e20a4ae8b7a230a75b7c22f038c268e92b92f03505913b5e6ee140f2`. 11 pages, statut `partial`. Le bloc `classification` dit encore `invoice` (`qwen2.5:1.5b`). Le type de sortie est `unknown`. `extracted_data` est `{}`. Le mot entier `invoice` ou `facture` est absent ; `Factures` au pluriel ne compte pas. La date `2022-01-01` du morceau 3 a été écartée parce qu’elle n’est pas dans l’OCR. Le titre `Intelligent Document Processing` est dans l’OCR à partir de la page 2, mais il n’est pas renvoyé comme champ de facture. `tests/ai/real_cdc.json` et `tests/ai/real_cdc_chunked.json` n’ont pas été réécrits.

## Classifieur par indices

```text
python -m pytest tests/ai/test_preprocessing.py tests/ai/test_cleaning.py tests/ai/test_paddle_interface.py tests/ai/test_schemas_grounding.py tests/ai/test_metrics.py tests/ai/test_document_ai_availability.py tests/ai/test_tesseract_engine.py tests/ai/test_funsd_loader.py tests/ai/test_empty_invoice_outcome.py tests/ai/test_max_pages.py tests/ai/test_chunk_merge.py tests/ai/test_ocr_language.py tests/ai/test_funsd_validation_split.py tests/ai/test_classification_cues.py -q --tb=short
```

Résultat : **47 passed, 1 warning, 2.86s**.

Facture, fixtures, page vide et mémo :

```text
python -m pytest tests/ai/test_real_invoice.py tests/ai/test_real_other_documents.py tests/ai/test_real_empty_and_unknown.py -q --tb=line --capture=no
```

Résultat : **7 passed, 36 warnings, 409.99s**.

| Fichier | Type final | Libellé modèle | Champs gardés |
| --- | --- | --- | --- |
| `tests/ai/real_invoice_after_classifier.json` | invoice | invoice | ACME SA, FAC-001, 2026-12-05, due_date null, 10000, 2000, 12000, EUR |
| `tests/ai/real_invoice_png_after_classifier.json` | invoice | invoice | même facture, rendu PNG |
| `tests/ai/real_generated_contract_after_classifier.json` | contract | contract | Service Agreement, ACME SA, Northwind Ltd, CTR-2026-14 |
| `tests/ai/real_generated_form_after_classifier.json` | form | form | Leave Request, Employee name, Ada Lovelace, Department, Research |
| `tests/ai/real_generated_administrative_after_classifier.json` | administrative | administrative | Residence Certificate, ADM-7781, 2026-03-15, City Hall |
| `tests/ai/real_empty_document.json` | unknown | non appelé | `{}`, statut `failed`, message OCR vide |
| `tests/ai/real_unknown_mention_memo.json` | unknown | contract | `{}` |

`tests/ai/last_real_run.json` et les anciens JSON de fixtures n’ont pas été réécrits.

Cahier des charges après le diagnostic :

```text
python tests/ai/run_cdc_classification_after.py
```

Sortie : `tests/ai/real_cdc_classification_after.json`. Code de sortie 0, 596 441 ms. Modèle : `{"document_type": "contract"}`. Décision : `unknown`. `extracted_data` : `{}`. 11 pages. SHA-256 inchangé. `tests/ai/real_cdc.json`, `tests/ai/real_cdc_chunked.json` et `tests/ai/real_cdc_not_invoice.json` n’ont pas été réécrits. FUNSD n’a pas été relancé.

## Non exécuté dans ces tests

LayoutLM, Donut, PaddleOCR et le binaire Tesseract. Leur interface répond `unavailable` ou `not_run`. Aucun réglage OCR n’a été essayé sur un échantillon d’entraînement après le score des 50 images. La note française synthétique déjà enregistrée n’a pas été relancée. Le français n’est pas prêt pour la production.

## Modèles Ollama sélectionnables

```text
python -m pytest tests/ai/test_ollama_model_choice.py tests/ai/test_classification_cues.py -q --tb=short
```

Résultat : **14 passed, 1 warning, 0.98s**.

Le défaut reste `qwen2.5:1.5b`. Une étiquette Llama ou Mistral absente de la liste locale est refusée sans `ollama pull`. Un hôte non local est refusé avant toute requête.

Facture relancée avec ce défaut, nouveau fichier seulement :

```text
python tests/ai/run_invoice_default_model.py
```

`tests/ai/real_invoice_default_qwen.json` : type `invoice`, ACME SA, FAC-001, 2026-12-05, due_date null, 10000, 2000, 12000, EUR. Modèle `qwen2.5:1.5b`. Les anciens JSON de facture n’ont pas été réécrits. `ollama list` ne contient que `qwen2.5:1.5b`.
