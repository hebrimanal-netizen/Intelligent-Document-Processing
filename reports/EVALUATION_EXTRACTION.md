# Évaluation extraction — 20 décembre 2026

Scores historiques : `results\scores_from_stored_proofs_2026-12-20_final.json`. Qwen non relancé. JSON historiques non réécrits. Champ absent : `null`.

## Scores stockés, quatre fixtures synthétiques

n = 4 documents, 23 champs. Exact match historique 21 / 23, soit 0.9130434782608695.

| Document | Précision | Rappel | F1 | Écart stocké |
| --- | ---: | ---: | ---: | --- |
| invoice | 1.0 | 1.0 | 1.0 | `due_date` `null` / `null` |
| contract | 0.8333333333333334 | 0.8333333333333334 | 0.8333333333333334 | `important_information` prédit `thirty days notice:` ; gold `Either party may end the agreement with thirty days notice.` |
| form | 1.0 | 0.75 | 0.8571428571428571 | `important_information` prédit `null` ; gold `Submit this form before the leave starts.` |
| administrative | 1.0 | 1.0 | 1.0 | aucun |

## Les deux erreurs

1. Contrat : Qwen a renvoyé le fragment `thirty days notice:`. EasyOCR avait réordonné la dernière ligne en `thirty` / `days notice:` / `Either party may end the agreement with`.
2. Formulaire : Qwen a renvoyé `null`. EasyOCR avait lu `Submit this form before the leave starts_`.

Les 21 autres champs stockés étaient déjà exacts : références, dates, montants, parties, valeurs de formulaire.

## Correctif 16:55

`clean_contract`, `clean_form` et `clean_administrative` récupèrent `important_information` depuis les lignes OCR restantes, hors libellés de schéma. Au plus 3 lignes et 20 jetons. Aucun mot n’est ajouté. Une paraphrase n’est pas conservée.

Rejeu du grounding sur les JSON Qwen stockés, sans rappeler Qwen : `results\extraction_recovery_2026-12-20.json`.

| Champ | Historique | Après récupération | Gold | Exact | Jetons |
| --- | --- | --- | --- | --- | --- |
| contrat `important_information` | `thirty days notice:` | `thirty days notice: Either party may end the agreement with` | `Either party may end the agreement with thirty days notice.` | non | oui |
| formulaire `important_information` | `null` | `Submit this form before the leave starts` | `Submit this form before the leave starts.` | non | oui |

Exact match après récupération : 21 / 23. Correspondance de jetons : 23 / 23. L’ordre et la ponctuation gold n’ont pas été inventés : l’OCR ne les avait pas écrits ainsi.

Les prompts demandent maintenant la phrase complète. Qwen n’a pas été relancé : RAM 2 302,59 Mo à 16:55:15.

## Non calculé

Pas de score d’extraction réel. Pas de gold de champs pour le cahier des charges. Pas d’intervalle d’incertitude : n = 4.
