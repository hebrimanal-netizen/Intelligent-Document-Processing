# Rapport d’évaluation

Les scores ci-dessous viennent d’exécutions réelles. Le jeu FUNSD complet n’a pas été scoré. Aucun score n’a été extrapolé.

## Sous-ensemble FUNSD, test officiel

Moteur : EasyOCR anglais, une fois, puis fermé. Référence : mots FUNSD joints dans l’ordre de lecture `(box[1], box[0])`. Fichiers : `tests/ai/funsd_test_subset_scores.json`. Pytest : `1 passed, 7 warnings in 236.37s`.

| Image | CER | WER | Mots référence | Mots OCR |
| --- | ---: | ---: | ---: | ---: |
| 82092117.png | 0.80817843866171 | 0.9865470852017937 | 223 | 105 |
| 82200067_0069.png | 0.8922155688622755 | 0.9940119760479041 | 167 | 60 |
| 82250337_0338.png | 0.8798798798798799 | 0.9953271028037384 | 214 | 102 |
| 82251504.png | 0.7915726109857035 | 0.9954954954954955 | 222 | 100 |
| 82252956_2958.png | 0.8425787106446777 | 0.9823008849557522 | 113 | 75 |

Moyenne de ces cinq fichiers seulement : CER 0.8428850418068494, WER 0.9907365089009368. `full_dataset_computed` est `false`. Les 45 autres images de test et les 149 images d’entraînement n’ont pas été passées à l’OCR pour un score. Aucun score LLM du jeu complet n’a été calculé.

## Deux appels `process_document`

Ce ne sont pas des scores de jeu. Les champs nuls sont conservés quand ils ne sont pas ancrés dans l’OCR. Aucun nouveau type d’entité n’a été étiqueté à la main.

| Image | Type retenu | Statut | Données |
| --- | --- | --- | --- |
| 82092117.png | invoice | partial | `supplier` = Gonorsi, présent dans l’OCR. Les autres champs facture sont null. Le modèle avait proposé un numéro, des dates et USD, écartés parce qu’ils ne sont pas dans l’OCR. |
| 82200067_0069.png | form | partial | Les quatre champs formulaire sont null. Le LLM a renvoyé deux fois un JSON invalide. |

`document_analysis.status` reste `not_run`. LayoutLM et Donut : `executed` false.

## Autres jeux

SROIE, CORD, RVL-CDIP et CUAD : non téléchargés, donc non scorés. FUNSD ne remplace pas un jeu de factures ou de contrats.

## Cahier des charges

Pas de transcription de référence, donc pas de CER ni de WER sur ce PDF. Les deux textes OCR sont dans `tests/ai/cdc_ocr_english.txt` et `tests/ai/cdc_ocr_french_latin.txt`.
