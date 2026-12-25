# Contrat JSON pour l’intégration

`process_document(file_path: str, document_type: str | None = None) -> dict`

L’appel avec un seul argument reste valable. `document_type` est optionnel. S’il est omis, `qwen2.5:1.5b` choisit le libellé. Un libellé hors `invoice`, `contract`, `form`, `administrative`, `unknown` fait échouer l’appel sans forcer le schéma facture.

Aucune clé existante n’a été renommée. Les ajouts de ce passage sont des messages dans `errors`, pas de nouveaux noms de champs.

## Clés de premier niveau

| Clé | Sens |
| --- | --- |
| `document_type` | Type retenu pour `extracted_data`. Peut différer de `classification.document_type`, qui est le libellé renvoyé par le modèle. |
| `source_name` | Nom du fichier, pas le chemin complet. |
| `extracted_text` | Texte OCR produit, y compris quand le prompt du LLM a été coupé. |
| `extracted_data` | Objet du schéma, ou `{}` si le type est `unknown`. Les absents sont `null`. |
| `document_analysis` | `status` vaut `not_run` tant que LayoutLM et Donut ne sont pas exécutés. `layoutlm` et `donut` ont `status: unavailable` et `executed: false`. |
| `processing_status` | `processed`, `partial` ou `failed`. `partial` si l’analyse de document n’a pas tourné. `failed` si l’OCR n’a aucun texte utilisable ou si une exception arrête le pipeline. |
| `errors` | Liste de chaînes. Vide si rien n’a été signalé. |
| `ocr` | `engine`, `page_count`, `full_text`, `pages` (lignes, confiance, boîtes), `errors`. |
| `raw_llm_output` | Texte brut du dernier appel utile, ou null. |
| `classification` | `source`, `model`, `document_type` (libellé brut du modèle), `raw_llm_output`, `final_document_type` (décision après les indices). `source` vaut `qwen2.5:1.5b`, `caller` ou `not_run`. |
| `field_evidence` | Objet frère de `extracted_data`. Une courte citation OCR par champ gardé. Les champs null sont absents. Les clés de `extracted_data` ne changent pas. |
| `unexecuted_components` | PaddleOCR et Tesseract, `executed: false`. |
| `ocr_comparison` | `status: not_run` tant que Paddle et Tesseract n’ont pas tourné. |

## Champs par type

| `document_type` | Clés de `extracted_data` |
| --- | --- |
| invoice | supplier, invoice_number, invoice_date, due_date, total_before_tax, tax_amount, total_including_tax, currency |
| contract | contract_title, parties, contract_reference, start_date, end_date, important_information |
| form | form_type, field_names, field_values, important_information |
| administrative | document_category, reference, date, issuing_organization, important_information |
| unknown | `{}` |

`parties` est une liste de chaînes ou null. `field_names` et `field_values` ont la même longueur. Une valeur non lue dans l’OCR devient null ; le nom ancré est gardé.

## Messages à ne pas confondre

- OCR vide : `OCR produced no usable text. Extraction was not started. This is not a local-model failure.` Statut `failed`. `classification.source` reste `not_run`.
- JSON du modèle inutilisable sur une facture : `The local model did not return usable invoice JSON...` Les champs restent null.
- Facture lue mais aucun champ ancré : `No invoice field was grounded...` Les champs restent null. Le type n’est pas retiré à cause d’un mot isolé.
- Contrat, formulaire ou administratif avec un JSON valide et tous les champs null : `The model returned valid JSON and every field is null...` C’est une extraction vide.
- JSON invalide ou erreur Ollama sur ces schémas : `The local model did not return usable JSON...` C’est un échec du modèle, pas une extraction vide.
- PDF plus long que le plafond : `PDF has N pages. Only the first M were rendered.`
- Prompt LLM coupé : `OCR text was truncated before the LLM call. extracted_text still contains the full OCR text.`

## Ce que l’intégrateur ne doit pas prendre pour un succès complet

`processing_status: partial` avec `document_analysis.status: not_run` signifie que l’OCR et le LLM ont pu produire un JSON, mais que LayoutLM et Donut n’ont pas tourné. Ce n’est pas une extraction par ces modèles.

Le moteur OCR du pipeline reste l’anglais. Le français passe par un `EasyOCREngine(languages=("fr",), download_enabled=False)` séparé, qui charge `F:\idp-models\easyocr\latin_g2.pth`. Il n’est pas le défaut de `process_document`.

## field_evidence

`field_evidence` est un objet ajouté à côté de `extracted_data`. Pour chaque champ dont la valeur n’est pas null, la valeur est une courte citation du texte OCR autour de cette valeur. Les champs null n’y figurent pas. Aucune clé de `extracted_data` n’a été renommée ni retirée.

`classification.document_type` est le libellé normalisé renvoyé par `qwen2.5:1.5b`, ou null si le modèle n’a pas renvoyé un libellé accepté. `classification.final_document_type` est la décision après lecture du titre, des en-têtes et du vocabulaire. Le `document_type` racine est cette décision. Une mention de `factures` ne suffit pas pour `invoice`. Un désaccord donne `unknown`.
