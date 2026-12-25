# Diagnostic de classification — cahier des charges

Source : `tests/ai/real_cdc_not_invoice.json`. Le PDF n’a pas été relu pour ce diagnostic. Les chiffres viennent de ce fichier et du code qui a produit l’appel.

## Ce que le modèle a répondu

Le bloc `classification` enregistré est :

```json
{"source": "qwen2.5:1.5b", "model": "qwen2.5:1.5b", "document_type": "invoice", "raw_llm_output": "{\"document_type\": \"invoice\"}"}
```

La sortie brute du modèle est exactement :

```text
{"document_type": "invoice"}
```

Il n’y a pas d’autre clé, pas de titre cité, pas de justification. Le prompt l’interdit : `Do not explain. Do not add other keys.`

## Ce que le classifieur a envoyé

`classify_document` nettoie le texte OCR puis, s’il dépasse 4 000 caractères, n’envoie que le préfixe. Le fichier contient l’erreur :

```text
OCR text was truncated before classification. extracted_text still contains the full OCR text.
```

Texte nettoyé : 14 039 caractères. Fenêtre envoyée : 4 000. Le mot entier `invoice` n’apparaît ni dans la fenêtre ni dans les 14 039 caractères (compte 0). Le mot entier `facture` n’apparaît pas non plus. Le pluriel `Factures` / `factures` apparaît 6 fois dans le texte complet et 2 fois dans la fenêtre.

Le titre est dans cette même fenêtre, au caractère 86 :

```text
CAHIER DES CHARGES
```

La première occurrence de `Factures` est au caractère 1 651, dans la synthèse, pas dans un en-tête de facture :

```text
1.3 Synthese
Element
Description
Factures
formulaires et documents #Jministratifs
sous diffcrents
contrats
```

La deuxième est au caractère 2 154, dans le contexte du projet :

```text
Les entreprises recoivent quotidiennement des factures, des contrats, des formulaires et des
documcnts administratifs sous diffcrents formats
```

La ligne de sommaire `6.2 Documents concernes` est au caractère 681. Elle nomme une section. Elle ne contient pas le mot `Factures`. Les autres `factures` des pages 5, 10 et 11 sont après le caractère 4 000 : le modèle ne les a pas reçus pour la classification.

## Prompt utilisé

`CLASSIFY_SYSTEM_PROMPT` demande une seule clé `document_type`, parmi `invoice`, `contract`, `form`, `administrative`, `unknown`, et dit :

```text
Choose invoice only when the text is a bill or invoice.
Choose unknown when the text is not enough to decide.
Do not explain. Do not add other keys.
```

Le prompt ne demande pas de comparer le titre, les titres de section et le vocabulaire. Il n’interdit pas explicitement une liste de types de documents. `invoice` est le premier libellé cité.

## Cause

Le libellé `invoice` ne vient pas d’une règle de mot-clé dans le classifieur. Le classifieur a envoyé les 4 000 premiers caractères et a pris le JSON du modèle tel quel. Cette fenêtre contient à la fois le titre `CAHIER DES CHARGES` et deux mentions de factures comme sujet (tableau de synthèse, puis phrase « des factures, des contrats, des formulaires »). Le modèle a quand même répondu `{"document_type": "invoice"}`, alors que le prompt réserve `invoice` à une facture. Le fichier ne contient pas de raison interne : le prompt interdit l’explication.

La troncature est réelle, mais elle n’a pas caché le titre. Elle a aussi laissé les deux mentions de factures dans la fenêtre. Le modèle n’a donc pas répondu `invoice` parce que le titre manquait.

Ensuite seulement, `apply_empty_invoice_outcome` a forcé la sortie à `unknown` parce que le mot entier `invoice` ou `facture` est absent. L’erreur enregistrée est :

```text
The local model returned invoice, but the OCR text does not contain the whole word invoice or facture. document_type was set to unknown and invoice fields were not kept. This is not an empty-OCR result.
```

Cette ligne est un correctif après coup. Elle ne dit pas pourquoi le modèle a choisi `invoice`. Le type de sortie du fichier est `unknown`, `extracted_data` est `{}`, et `classification.document_type` reste `invoice`.

## Après le classifieur par indices

Le PDF a été relu ensuite, sans écraser les JSON précédents. Fichier : `tests/ai/real_cdc_classification_after.json`. 11 pages, SHA-256 inchangé, 596 441 ms.

Le modèle a répondu :

```text
{"document_type": "contract"}
```

`classification.document_type` vaut `contract`. `classification.final_document_type` et le `document_type` racine valent `unknown`. `extracted_data` est `{}`. L’erreur enregistrée est :

```text
The OCR title is a cahier des charges. The model label was not administrative. document_type was set to unknown.
```

Le nouveau prompt n’a plus produit `invoice`. Il a produit `contract`, parce que le texte parle aussi de contrats. Le titre `CAHIER DES CHARGES` ne donne pas un en-tête de contrat. Le type administratif n’a pas été forcé : le modèle ne l’a pas choisi. La sortie reste `unknown`.
