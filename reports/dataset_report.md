# Rapport jeux de données

Date du contrôle : 2026-12-07. Aucun score de ce rapport n’est un score de jeu complet.

## FUNSD — chargé et contrôlé

Copie lue par `ai_engine/datasets/funsd.py` : `datasets/forms/funsd`. L’archive d’origine reste `F:\idp-data\funsd\dataset.zip` (16 838 830 octets, SHA-256 `c31735649e4f441bcbb4fd0f379574f7520b42286e80b01d80b445649d54761f`). Page de licence : https://guillaumejaume.github.io/FUNSD/work/ — usage non commercial, recherche et enseignement. Les images viennent de RVL-CDIP.

Splits officiels seulement : `training_data` 149 images et 149 annotations, `testing_data` 50 images et 50 annotations. Aucun dossier validation. Aucun fichier de test n’a été déplacé vers l’entraînement. Les JSON d’annotation d’origine n’ont pas été réécrits.

Format interne, produit à la lecture : pour chaque image, `words` reprend `text` et `box` de chaque mot, `entities` reprend `id`, `label`, `text`, `box`, `linking` et les mots de l’entité. `reading_order_text` joint les mots non vides après tri `(box[1], box[0])`.

Contrôle enregistré dans `tests/ai/funsd_validation_stats.json` :

| Contrôle | Résultat |
| --- | --- |
| Images sans annotation, ou l’inverse | 0 |
| Même nom dans train et test | 0 |
| Groupes d’images au même MD5 | 0 |
| Entités sans mot | 0 |
| Boîtes de mot qui ne sont pas une liste de 4 nombres | 0 |
| Mots | 31 485 |
| Libellés | question 4 343, answer 3 623, other 1 214, header 563 |

FUNSD est un jeu de formulaires. Il ne couvre pas les factures ni les contrats.

## Non téléchargés

| Jeu | Taille constatée | Licence lue | Décision |
| --- | --- | --- | --- |
| SROIE miroir GitHub | 285 327 Ko | MIT du README de code seulement. Page RRC non lue (certificat TLS). | non téléchargé |
| CORD | `usedStorage` 15 042 629 830 octets | CC-BY-4.0 | non téléchargé |
| RVL-CDIP | `rvl-cdip.tar.gz` 38 762 320 458 octets | renvoi UCSF, carte Hugging Face `other` | non téléchargé, y compris le fichier d’étiquettes de 6 359 157 octets |
| CUAD | dépôt GitHub 18 213 Ko, README 404, taille des PDF non prouvée sous 50 Mo | page Atticus : CC BY 4.0, 510 contrats | non cloné |

Les dossiers `datasets/invoices`, `datasets/contracts` et `datasets/administrative` ne contiennent pas ces jeux. Les PDF `tests/ai/fixtures/generated_*.pdf` sont des fixtures du projet.
