# Conformité au cahier des charges

Contrôle du code et des JSON déjà produits. Après ce contrôle, Qwen, Llama et Mistral sont devenus des noms sélectionnables, sans téléchargement. Aucun composant n’est marqué « Terminé et testé » sans un passage réel. Les workflows, FastAPI, n8n, Celery, PostgreSQL, MongoDB, Streamlit et React sont hors de ma partie.

| Exigence officielle | État réel | Preuve de test | Travail restant |
| --- | --- | --- | --- |
| OCR EasyOCR | Partiellement terminé | Facture `tests/ai/real_invoice_after_classifier.json`, moteur `easyocr`. FUNSD 50 images : `tests/ai/funsd_test50_original_pixels.json`, CER 0.5569094704946305, WER 0.7694541964481126. Cahier des charges relu en 11 pages. | Le défaut reste l’anglais. Le passage latin sur le cahier des charges est une comparaison, pas une mise en production. Le français n’est pas prêt. |
| PaddleOCR | Non implémenté | L’interface répond `unavailable` et `executed: false`. Aucun texte Paddle n’existe. Wheel mesuré : `paddlepaddle-3.3.1-cp311-cp311-win_amd64.whl`, 104 785 835 octets. | Installation seulement après accord. Le wheel dépasse 50 Mo. |
| Tesseract | Partiellement terminé | Auparavant non exécuté : le binaire était absent et aucun texte Tesseract n’avait été produit. Le 2026-12-08, `F:\Tesseract-OCR\tesseract.exe` v5.5.3.20260724 a réellement lu la facture anglaise et la note française. Le pipeline par défaut reste EasyOCR. Détail dans la section datée en fin de fichier. | Pas branché dans `process_document`. Le PATH global n’a pas été modifié. |
| LayoutLM | Non implémenté | `reports/deep_learning_report.md`. `pytorch_model.bin` mesuré à 453 093 832 octets, fichier absent. `transformers` absent. `document_analysis.status` = `not_run`, `executed: false`. | Téléchargement des poids seulement après accord. |
| Donut | Non implémenté | Même rapport. `pytorch_model.bin` mesuré à 809 168 699 octets, fichier absent. Aucun passage. | Téléchargement des poids seulement après accord. |
| Qwen via Ollama | Terminé et testé | Défaut `qwen2.5:1.5b`. Nouvelle facture `tests/ai/real_invoice_default_qwen.json`. `ollama list` ne contient que cette étiquette. Pas de cloud et pas de `ollama pull`. | Aucun autre étiquette Qwen n’est installée. |
| Llama | Non testé | Le nom est accepté par le client. Un nom absent de `/api/tags` est refusé sans pull : `tests/ai/test_ollama_model_choice.py`. Aucune génération Llama. | L’étiquette n’est pas installée. Taille non mesurée, aucun catalogue distant consulté. |
| Mistral | Non testé | Même test unitaire. Aucune génération Mistral. `ollama list` ne le contient pas. | Même limite que Llama. Taille non mesurée. |
| Quatre types de documents | Partiellement terminé | Facture, contrat, formulaire et administratif générés : types conservés dans `tests/ai/real_invoice_after_classifier.json`, `real_generated_contract_after_classifier.json`, `real_generated_form_after_classifier.json`, `real_generated_administrative_after_classifier.json`. | Ce sont des fixtures du projet, pas des archives publiques. Le cahier des charges externe sort `unknown`. |
| Prétraitement | Partiellement terminé | `tests/ai/test_preprocessing.py` dans le lot unitaire **47 passed**. Le pipeline rend les PDF. | Le score FUNSD officiel est sur les pixels d’origine : le flou, le CLAHE et le redressement dégradaient l’OCR. Ce réglage n’a pas été reporté sur la facture. |
| Structuration et validation | Partiellement terminé | Champs absents du texte OCR mis à `null`. Facture ACME ancrée. Date `2022-01-01` du cahier des charges écartée. `field_evidence` cite le passage OCR des valeurs gardées. | La qualité du petit modèle reste faible sur un long document. |
| LLM uniquement local | Partiellement terminé | Hôte `http://127.0.0.1:11434`. Aucun LLM cloud. Qwen, Llama et Mistral sont les seules familles acceptées. Un hôte non local est refusé avant toute requête. | Seul `qwen2.5:1.5b` est installé et a été exécuté. |
| Ne pas inventer de champs | Terminé et testé | `tests/ai/test_schemas_grounding.py` et `tests/ai/test_empty_invoice_outcome.py`. Les valeurs réelles de la facture sont dans l’OCR. | À conserver à chaque nouveau modèle. |
| FUNSD | Partiellement terminé | 149 images d’entraînement, 50 de test, liste de validation de 20 noms non déplacés. CER/WER des 50 images de test cités ci-dessus. | Pas de score LLM sur ces 50 images. Pas de score OCR des 149. LayoutLM n’a pas lu FUNSD. |
| Critère : lire les documents | Partiellement terminé | EasyOCR a lu la facture, les fixtures et 11 pages du cahier des charges. | PaddleOCR et Tesseract n’ont pas lu. |
| Critère : analyser par deep learning | Non implémenté | LayoutLM et Donut : `executed: false`. | Poids absents, au-dessus de 50 Mo. |
| Critère : extraire par LLM local | Partiellement terminé | Qwen extrait la facture et les trois fixtures. | Llama et Mistral non exécutés. Le cahier des charges n’a pas de champs extraits. |
| Critère : structurer les données | Partiellement terminé | JSON par schéma, valeurs ancrées, champs manquants à `null`. | Pas de schéma deep learning. |
| Critère : workflows | Hors de ma partie | n8n et Celery ne sont pas dans `ai_engine/`. Aucun workflow n’a été lancé par cette partie. | Équipe automation. |
| Critère : bases de données | Hors de ma partie | PostgreSQL et MongoDB ne sont pas modifiés. Aucune écriture en base. | Équipe bases de données. |
| FastAPI, Streamlit ou React | Hors de ma partie | L’exemple FastAPI du README n’est pas branché. Aucun fichier `backend/` ou `frontend/` n’a été modifié. | Équipe application. |

Les critères d’acceptation du professeur ne sont pas tous remplis.

## Tesseract — 2026-12-08

Le binaire a été exécuté. Installation silencieuse uniquement dans `F:\Tesseract-OCR`. Le PATH global et le pipeline facture n’ont pas été modifiés. `tesseract_cmd` n’a été fixé que dans le processus de test.

| Élément | Valeur |
| --- | --- |
| Installeur | `F:\idp-installers\tesseract-ocr-w64-setup-5.5.3.20260724.exe`, 26 573 224 octets |
| `tesseract.exe` | `F:\Tesseract-OCR\tesseract.exe`, 1 867 784 octets |
| `eng.traineddata` | `F:\Tesseract-OCR\tessdata\eng.traineddata`, 4 113 088 octets |
| `fra.traineddata` | `F:\Tesseract-OCR\tessdata\fra.traineddata`, 1 130 365 octets, ajouté après l’installation parce que la section française est facultative |
| Version | `tesseract v5.5.3.20260724` |
| Langues | `eng`, `fra`, `osd` |
| Espace libre F: avant téléchargement | 48 132 415 488 octets |
| Espace libre F: avant installation | 48 105 840 640 octets |
| Espace libre F: après | 47 988 076 544 octets |

`--version` :

```text
tesseract v5.5.3.20260724
 leptonica-1.87.0
  libgif 5.2.2 : libjpeg 8d (libjpeg-turbo 3.1.3) : libpng 1.6.58 : libtiff 4.7.2 : zlib 1.3.1 : libwebp 1.6.0 : libopenjp2 2.5.4
 Found AVX2
 Found AVX
 Found FMA
 Found SSE4.1
 Found libarchive 3.8.8 zlib/1.3.2 liblzma/5.8.3 bz2lib/1.0.8 liblz4/1.10.0 libzstd/1.5.7 expat/expat_2.8.2 cng/1.0 libb2/system
 Found libcurl/8.21.0 Schannel zlib/1.3.2 brotli/1.2.0 zstd/1.5.7 libidn2/2.3.8 libpsl/0.21.5 libssh2/1.11.1 WinLDAP
```

`--list-langs` :

```text
List of available languages in "F:\Tesseract-OCR/tessdata/" (3):
eng
fra
osd
```

Textes lus sur les mêmes rendus. Source : `tests/ai/tesseract_ocr_compare.json`. La note française existait déjà : `tests/ai/fixtures/generated_french_note.pdf`. Le cahier des charges n’a pas été relu pour cet essai.

Facture anglaise, Tesseract `eng` :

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

Facture anglaise, EasyOCR `en`, sans nouveau téléchargement :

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

Note française, Tesseract `fra` :

```text
PROJECT-GENERATED FIXTURE
NOT A PUBLIC DATASET

NOTE FRANÇAISE

Client: Société Générale

Date: 2026-12-07

Montant: 1234,50 EUR

Objet: réception du matériel déjà livré.
```

Note française, EasyOCR `fr` (`latin_g2.pth` déjà présent) :

```text
PROJECT-GENERATED FIXTURE
NOT A PUBLIC DATASET
NOTE FRANÇAISE
Client: Société Générale
Date: 2026-12-07
Montant: 1234,50 EUR
Objet: réception du matériel déjà livré.
```

Les deux moteurs ont produit les mêmes chaînes utiles sur ces deux fixtures générées. Ce n’est pas une comparaison sur un jeu public, et le français n’est pas déclaré prêt pour la production. PaddleOCR, LayoutLM, Donut, Llama et Mistral n’ont pas été installés.
