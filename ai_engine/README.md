# Moteur documentaire

`process_document(file_path, document_type=None)` enchaîne la validation du fichier, le prétraitement, l’OCR, l’état des modèles LayoutLM et Donut, la libération de la mémoire OCR, puis Qwen local via Ollama. Les valeurs absentes du texte OCR deviennent `null`.

## Lancer

Interpréteur : `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`

```python
from ai_engine import process_document

result = process_document(r"tests\ai\fixtures\sample_invoice.pdf")
```

`document_type` peut valoir `invoice`, `contract`, `form`, `administrative` ou `unknown`. S’il est omis, `qwen2.5:1.5b` choisit le libellé. Aucune règle de mots-clés ne remplace cette réponse. Un libellé hors liste échoue sans forcer le schéma facture.

Le modèle Ollama par défaut reste `qwen2.5:1.5b`. `OLLAMA_MODEL` peut nommer une étiquette Qwen, Llama ou Mistral déjà installée. Si cette étiquette n’est pas dans `ollama list`, l’appel s’arrête sans `ollama pull`. Aucun hôte autre que l’Ollama local n’est contacté.

## Exemple FastAPI

Ce bloc n’est pas branché sur un backend. Il montre seulement l’appel.

```python
from pathlib import Path
import tempfile

from fastapi import FastAPI, UploadFile

from ai_engine import process_document

app = FastAPI()

@app.post("/documents")
async def read_document(file: UploadFile, document_type: str | None = None):
    suffix = Path(file.filename or "document.pdf").suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as handle:
        handle.write(await file.read())
        saved = handle.name
    return process_document(saved, document_type=document_type)
```

## Schémas

Tous les champs manquants sont `null`. `parties` est une liste de chaînes ou `null`. `field_names` et `field_values` ont la même longueur ; une valeur non lue dans l’OCR devient `null` sans être inventée. `important_information` doit être une copie du texte OCR, sinon `null`.

| Type | Champs |
| --- | --- |
| invoice | supplier, invoice_number, invoice_date, due_date, total_before_tax, tax_amount, total_including_tax, currency |
| contract | contract_title, parties, contract_reference, start_date, end_date, important_information |
| form | form_type, field_names, field_values, important_information |
| administrative | document_category, reference, date, issuing_organization, important_information |
| unknown | objet vide, pas de champs facture |

Statuts : `processed`, `partial`, `failed`. Si LayoutLM et Donut ne tournent pas alors que l’OCR et le LLM ont produit un résultat, le statut est `partial`.

Le JSON conserve le texte OCR, les lignes avec confiance et boîtes, la sortie brute du LLM, `document_analysis`, `classification`, `errors`, et l’état non exécuté de PaddleOCR et Tesseract.

## Ce qui a été exécuté

- EasyOCR anglais, poids déjà présents dans `F:\idp-models\easyocr`. Le pipeline par défaut reste en anglais.
- `latin_g2.zip` (14 284 936 octets) a été téléchargé dans `F:\idp-models\easyocr`. Le MD5 de `latin_g2.pth` correspond à `469869130aad1a34e8f9086f4262bc59`. Une comparaison anglais / latin a été exécutée sur les 11 pages du cahier des charges. Textes : `tests/ai/cdc_ocr_english.txt` et `tests/ai/cdc_ocr_french_latin.txt`.
- Ollama `qwen2.5:1.5b` sur la facture fixture, son rendu PNG, trois PDF générés, le cahier des charges, et deux images FUNSD de test.
- Résultats réels : `tests/ai/last_real_run.json`, `tests/ai/real_invoice_png.json`, `tests/ai/real_generated_contract.json`, `tests/ai/real_generated_form.json`, `tests/ai/real_generated_administrative.json`, `tests/ai/real_cdc.json` (5 pages, conservé), `tests/ai/real_cdc_11pages.json`, `tests/ai/real_funsd_82092117.json`, `tests/ai/real_funsd_82200067_0069.json`.
- FUNSD, archive de 16 838 830 octets, copié sans créer de split validation. CER et WER seulement sur cinq images de test : `tests/ai/funsd_test_subset_scores.json`. Le score du jeu complet n’a pas été calculé.

## Ce qui n’a pas été exécuté

- PaddleOCR : non installé. Le wheel Windows cp311 `paddlepaddle` 3.3.1 fait 104 785 835 octets. `pip download --dry-run` n’existe pas dans pip 24.0. `pip install --dry-run` a quand même téléchargé des wheels dans `F:\pip-cache`, dont ce wheel de 104,8 Mo et `opencv-contrib-python` de 45,5 Mo, puis a affiché `Would install` sans installer. Le cache a été supprimé. Aucun texte Paddle n’a été produit et aucune comparaison n’a été calculée. Détail : `tests/ai/paddle_size_check.json`.
- Tesseract : le binaire est absent du PATH et des chemins Windows usuels. Le moteur le dit et ne renvoie pas de texte. Le paquet `pytesseract` est présent.
- LayoutLM : `transformers` absent, pas de poids locaux. Un HEAD du 2026-12-07 sur `microsoft/layoutlm-base-uncased` `pytorch_model.bin` a renvoyé `Content-Length` 453 093 832. Fichier non téléchargé. Statut du modèle : `unavailable`. Statut global : `not_run`.
- Donut : même situation. HEAD de `naver-clova-ix/donut-base` `pytorch_model.bin` : 809 168 699 octets. `model.safetensors` a répondu 404. Non téléchargé, non exécuté.
- SROIE, CORD, RVL-CDIP et CUAD : non téléchargés. Tailles et licences dans `datasets/manifest.json`.

Commandes à lancer seulement après autorisation d’un téléchargement supérieur à 50 Mo :

```text
pip install transformers
huggingface-cli download microsoft/layoutlm-base-uncased --local-dir F:\idp-models\layoutlm
huggingface-cli download naver-clova-ix/donut-base --local-dir F:\idp-models\donut
```

Les fonctions `run_layoutlm` et `run_donut` utilisent `local_files_only=True`. Le service ne les appelle pas avec des jetons fictifs.

## Décisions machine

- Pas de GPU NVIDIA. Le fichier `torch/version.py` contient `__version__ = '2.13.0+cpu'` et `cuda = None`. Torch n’est pas importé dans le pipeline pour ne pas le charger en même temps qu’EasyOCR ou qu’Ollama.
- EasyOCR est fermé avant l’appel Ollama. Un seul modèle lourd est chargé dans le processus Python.
- Si la RAM libre passe sous 1,5 Go, un modèle transformer n’est pas démarré. Paddle n’est pas démarré du tout sur cette machine.
- Les caches d’installation visés étaient `F:\pip-cache` et `F:\Temp`. Le disque D: n’a pas été utilisé.
- Le pipeline OCR par défaut reste anglais. `AI_MAX_PAGES` vaut 11, donc le cahier des charges de 11 pages est rendu en entier. Le texte envoyé au LLM est toujours tronqué à 4 000 caractères, et cette troncature est écrite dans `errors`. `extracted_text` garde le texte OCR produit.
- Un OCR sans texte utilisable donne `processing_status` `failed` et le message `OCR produced no usable text`. Le LLM n’est pas appelé. Ce n’est pas la même erreur qu’un JSON invalide du modèle.
- La classification lit le titre, les titres de section et le vocabulaire ensemble. `invoice` exige un en-tête `invoice` ou `facture`. Une mention de `factures` dans une liste, ou un titre `CAHIER DES CHARGES`, ne devient pas une facture. Un désaccord entre le modèle et les indices donne `unknown`. Un résultat incertain n’est pas converti en facture. `classification.document_type` garde le libellé du modèle. `classification.final_document_type` et `document_type` sont la décision. Une facture dont tous les champs sont null garde le schéma et un message d’extraction vide. Un JSON invalide ou une erreur Ollama est un échec du modèle, avec un message distinct.
- `AI_OCR_LANG` vaut `en` ou `fr`. La valeur omise ou inconnue reste `en`. `fr` charge `latin_g2.pth` déjà présent dans `F:\idp-models\easyocr` et ne retire pas `english_g2.pth`. La note française générée n’est pas une preuve de production. Le cahier des charges externe reste la preuve française déjà enregistrée.
- Un PDF de plusieurs pages est découpé par page avant Qwen, au plus 12 morceaux de 4 000 caractères. Une valeur est gardée seulement si les morceaux non nuls sont d’accord. Un conflit met le champ à null. EasyOCR est fermé avant Ollama. Chaque appel a un délai de 180 secondes.

## Limites connues

Sur `tests/ai/real_cdc_11pages.json`, `qwen2.5:1.5b` a encore répondu `invoice` et tous les champs ancrés étaient null. La règle ci-dessus a mis `document_type` à `unknown`. L’ancien passage de 5 pages (`tests/ai/real_cdc.json`) classait aussi `invoice` avec des champs null ; ce fichier n’a pas été réécrit. `tests/ai/real_cdc_chunked.json` avait gardé le titre comme facture. `tests/ai/real_cdc_not_invoice.json` relit le même PDF : classification `invoice`, sortie `unknown`, `extracted_data` vide. Le statut reste `partial` parce que LayoutLM et Donut ne tournent pas. Les fixtures générées ne sont pas des jeux publics. Les CER/WER FUNSD officiels couvrent les 50 images de test en pixels d’origine : CER 0.5569094704946305, WER 0.7694541964481126. Les moyennes des 5 et des 15 images restent dans leurs fichiers d’origine. LayoutLM, Donut, PaddleOCR et Tesseract n’ont pas été exécutés. Le français n’est pas prêt pour la production.
