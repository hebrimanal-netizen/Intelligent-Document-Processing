# FUNSD

Chargement réel de la copie `datasets/forms/funsd`. L’archive d’origine reste `F:\idp-data\funsd\dataset.zip` (16 838 830 octets). Les JSON d’annotation n’ont pas été réécrits. Aucun split validation n’a été créé. Aucun fichier de test n’a été déplacé vers l’entraînement.

## Comptages

Source : `tests/ai/funsd_validation_stats.json`, produit par `tests/ai/collect_funsd_stats.py`.

| Contrôle | Résultat |
| --- | ---: |
| Images et annotations d’entraînement | 149 / 149 |
| Images et annotations de test | 50 / 50 |
| Images sans annotation, ou l’inverse | 0 |
| Même nom dans les deux splits | 0 |
| Groupes d’images au même MD5 | 0 |
| Entités sans mot | 0 |
| Boîtes de mot invalides | 0 |
| Mots | 31 485 |
| Dossier validation | absent |

Libellés lus dans les annotations : question 4 343, answer 3 623, other 1 214, header 563.

Le chargeur `ai_engine/datasets/funsd.py` associe chaque PNG à son JSON, reprend `text` et `box` de chaque mot, et `id`, `label`, `text`, `box`, `words`, `linking` de chaque entité. `linking` est la relation telle qu’elle est dans le fichier. Le test `tests/ai/test_funsd_loader.py` saute seulement si le dossier est absent ; sinon il exige 149 et 50, et au moins une relation sur chacune des cinq images de test nommées. Ce test fait partie des **26 passed**.

## Évaluation, pas le jeu complet

Cinq images officielles de `testing_data` seulement :

| Image | CER | WER |
| --- | ---: | ---: |
| 82092117.png | 0.80817843866171 | 0.9865470852017937 |
| 82200067_0069.png | 0.8922155688622755 | 0.9940119760479041 |
| 82250337_0338.png | 0.8798798798798799 | 0.9953271028037384 |
| 82251504.png | 0.7915726109857035 | 0.9954954954954955 |
| 82252956_2958.png | 0.8425787106446777 | 0.9823008849557522 |

Moyenne de ces cinq fichiers avec le prétraitement : CER 0.8428850418068494, WER 0.9907365089009368. Ce fichier de score n’a pas été réécrit.

Une seconde mesure, sur les pixels d’origine, est dans `reports/FUNSD_OCR_DIAGNOSIS.md` et `tests/ai/funsd_test_slice15_original_pixels.json`. Moyenne des mêmes cinq : CER 0.5358032735502314, WER 0.7612314957174995. Moyenne des 15 premières images de test : CER 0.5458535363233981, WER 0.7624367604466935.

Les 50 images officielles de `testing_data` ont ensuite été scorées avec la même méthode. Fichier : `tests/ai/funsd_test50_original_pixels.json`. Moyenne : CER 0.5569094704946305, WER 0.7694541964481126. Les 149 images d’entraînement n’ont pas été scorées. Le détail et les documents les plus durs sont dans `reports/FUNSD_OCR_DIAGNOSIS.md`.

Contrôle de la liste de validation : 20 noms, tous dans les 149 d’entraînement, aucun dans les 50 de test. Intersection validation/test : vide. Si la liste est exclue d’un futur ajustement, il reste 129 images d’entraînement. Les fichiers n’ont pas été déplacés.

## Validation interne

Liste : `datasets/forms/funsd/validation_from_training.json`. Ce sont les 20 derniers noms alphabétiques de `training_data`. Ils n’ont pas été déplacés ni copiés. Aucun fichier de `testing_data` n’y figure. Le train officiel reste 149 images. Le test officiel reste 50. Si cette liste est exclue d’un futur entraînement, il resterait 129 images d’entraînement. Elle n’est pas un score de test.

Deux appels `process_document`, qui ne sont pas un score de jeu :

- `82092117.png` : type `invoice`, statut `partial`, `supplier` = Gonorsi ancré dans l’OCR, les autres champs facture null.
- `82200067_0069.png` : type `form`, statut `partial`, quatre champs null, JSON du modèle invalide deux fois.

FUNSD ne couvre pas les factures ni les contrats.
