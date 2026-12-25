# Évaluation

Les fonctions sont dans `ai_engine/evaluation/metrics.py`.

- CER = distance de Levenshtein des caractères / nombre de caractères de la référence. Référence vide et hypothèse non vide : `None`, le score n’est pas inventé.
- WER = même distance sur les mots séparés par des espaces / nombre de mots de la référence.
- Précision, rappel et F1 portent sur l’égalité exacte des champs. Deux `null` ne comptent pas. Un champ différent compte comme faux positif et faux négatif.

## Mesures unitaires, pas des scores de jeux

Commande et résultat : voir `ai_engine/TEST_REPORT.md`, test `tests/ai/test_metrics.py`, inclus dans les 16 tests passés.

Valeurs vérifiées par ce test :

- `cer("kitten", "sitting")` = 0,5
- `cer("sitting", "kitten")` = 3/7
- `wer("the dog", "the cat")` = 0,5
- F1 exacte sur un exemple de trois champs = 0,5
- Un fichier d’annotations absent donne `computed: false` et des scores `null`

## Jeux de données

EasyOCR anglais a un CER et un WER sur cinq images nommées de `testing_data` FUNSD. La moyenne de ce sous-ensemble est dans `reports/evaluation_report.md` et `tests/ai/funsd_test_subset_scores.json`. Ce n’est pas un score des 50 images de test, ni des 149 d’entraînement.

SROIE, CORD, RVL-CDIP et CUAD n’ont pas été téléchargés. Aucun CER, WER ou F1 n’existe pour eux. Aucun score LLM de jeu complet n’a été calculé.
