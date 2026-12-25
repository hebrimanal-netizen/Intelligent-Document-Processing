# Évaluation classification — 20 décembre 2026

Source : `results\scores_from_stored_proofs_2026-12-20_final.json`. Classifieur non relancé : RAM insuffisante pour Qwen dans cette passe. `unknown` est un refus.

## Quatre fixtures synthétiques officielles

n = 4. Correct : 4. Accuracy stockée : 1.0.

| Gold | Preuve | Prédit |
| --- | --- | --- |
| invoice | `tests\ai\real_invoice_after_classifier.json` | invoice |
| contract | `tests\ai\real_generated_contract_after_classifier.json` | contract |
| form | `tests\ai\real_generated_form_after_classifier.json` | form |
| administrative | `tests\ai\real_generated_administrative_after_classifier.json` | administrative |

Ces chiffres ne se généralisent pas. n = 4.

## Refus `unknown`

| Preuve | Prédit |
| --- | --- |
| `tests\ai\real_empty_document.json` | unknown |
| `tests\ai\real_unknown_mention_memo.json` | unknown |
| `tests\ai\real_cdc_not_invoice.json` | unknown |

Les tests légers vérifient aussi qu’un `document_type` invalide n’extrait aucun schéma.

## Non calculé

Pas d’accuracy réelle à quatre catégories. Le cahier des charges réel est `unknown`.
