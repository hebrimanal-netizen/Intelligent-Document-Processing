# Bilan IA et data science — soutenance, 18 décembre 2026

Racine : `F:\Intelligent-Document-Processing`. Aucune preuve antérieure n’a été réécrite. FUNSD n’a pas été rescoré. Qwen n’a pas été supprimé. F: libre en fin de mesure : 20 031 578 112 octets, au-dessus de 10 Go.

RAM libre au moment de l’évaluation Tesseract : 1,77 Go (`GlobalMemoryStatusEx`). Mesure suivante : 1 945,1 Mo (`FreePhysicalMemory`). Ces deux mesures ne sont pas interchangeables avec l’espace disque.

## Ce qui a été exécuté aujourd’hui

Tesseract `F:\Tesseract-OCR\tesseract.exe`, langue `eng`, sur six fixtures générées par le projet. Ce ne sont pas des documents SROIE, CORD ou FUNSD.

Fichier : `F:\idp-data\results\ocr_tesseract_synthetic_2026-12-18.json`. `executed` true.

Le moteur rend un mot par ligne. Le CER brut compte donc les sauts de ligne comme des erreurs. Le score comparable replie les blancs avant le calcul. Les deux sont dans le JSON.

| Fixture | WER brut | CER après repli des blancs | WER après repli des blancs | Secondes |
| --- | ---: | ---: | ---: | ---: |
| `sample_invoice.pdf` | 0 | 0 | 0 | 2,804 |
| `generated_contract.pdf` | 0 | 0 | 0 | 0,817 |
| `generated_form.pdf` | 0 | 0 | 0 | 0,799 |
| `generated_administrative.pdf` | 0 | 0 | 0 | 0,972 |
| `generated_french_note.pdf` | 0,09090909090909091 | 0,012121212121212121 | 0,09090909090909091 | 0,736 |
| `blank_document.pdf` | 0 | 0 | 0 | 0,470 |

Moyenne sur les cinq fixtures qui ont un texte de référence : CER 0,0024242424242424242, WER 0,01818181818181818. Temps moyen des six pages : 1,100 s. La note française a été lue avec `eng` : `FRANÇAISE` est devenu `FRANCAISE`, `déjà` est devenu `déja`. Ce n’est pas une validation du français.

Le document vide a rendu un texte vide. Aucun mot n’a été inventé.

## Scores recalculés, pas une nouvelle inférence

Fichier : `F:\idp-data\results\scores_from_stored_proofs_2026-12-18.json`.

Classification, 7 preuves déjà enregistrées : 6 fixtures synthétiques et le cahier des charges réel. Accuracy 1,0 (7/7). Précision, rappel et F1 valent 1,0 pour invoice, contract, form, administrative et unknown sur cet échantillon seulement. Le cahier des charges a pour sortie `unknown`. Ce n’est pas un banc public.

Extraction, correspondance exacte des champs, quatre fixtures :

| Preuve | F1 | Écart |
| --- | ---: | --- |
| facture ACME | 1,0 | aucun |
| contrat | 0,8333333333333334 | `important_information` vaut `thirty days notice:` au lieu de la phrase entière |
| formulaire | 0,8571428571428571 | `important_information` est null |
| document administratif | 1,0 | aucun |

## Jeu public déjà mesuré, non recalculé

EasyOCR anglais, FUNSD, 50 images officielles de test, pixels d’origine : CER 0,5569094704946305, WER 0,7694541964481126. Fichier `tests/ai/funsd_test50_original_pixels.json`. `full_dataset_computed` reste faux. Ce score ne couvre ni les factures ni les contrats.

## Comparaison des moteurs

Une comparaison dans les mêmes conditions n’a pas été refaite. EasyOCR et PaddleOCR n’ont pas été chargés : la RAM libre était sous 3 500 Mo, seuil déjà appliqué à PaddleOCR. La preuve Paddle du 10 décembre porte sur une seule facture synthétique. Elle ne devient pas un score général.

## Modèles

| Modèle | État | Preuve |
| --- | --- | --- |
| Qwen `qwen2.5:1.5b` | listé, stockage F: déjà validé, pas de nouvelle inférence | RAM 1 922,1 Mo, sous 2 500 Mo. `F:\idp-data\results\qwen_f_storage_2026-12-18.json`, `executed` false |
| LayoutLM | preuve du 12/12 réutilisée, pas de nouvelle passe | `layoutlm_inference_2026-12-12.json`, `executed` true, 1 332 octets, 2026-12-12 19:38:32. Poids 453 093 832 octets. Intégration : le pipeline appelle `analyze_document`, qui ne charge le modèle que si les jetons, les boîtes et la RAM le permettent |
| Llama `llama3.2:1b` | non installé, non exécuté | RAM sous 4 000 Mo. Pas de pull |
| Donut | non exécuté | poids absents, RAM sous 5 500 Mo. Pas de téléchargement |
| Mistral `mistral:7b` | non installé, non exécuté | RAM sous 8 000 Mo. Pas de pull |

Un seul modèle aurait été chargé à la fois. Aucun ne l’a été aujourd’hui, hors Tesseract.

## Pipeline

Le code enchaîne document, OCR, classification, Document AI, LLM local, extraction et JSON. Les catégories restent invoice, contract, form, administrative. Un cas incertain reste `unknown`. Un OCR vide arrête l’extraction et n’invente pas de champs. Une erreur Ollama est renvoyée comme erreur, avec une seule relance si le JSON est invalide.

Ce passage complet n’a pas été relancé aujourd’hui, parce que le défaut EasyOCR plus Qwen n’a pas été chargé. Les sorties des quatre catégories restent les JSON `tests/ai/real_*_after_classifier.json`.

## Robustesse déjà prouvée, non rejouée

- Document vide : `tests/ai/real_empty_document.json`, `document_type` unknown, texte vide.
- Mémo qui mentionne des factures sans en être une : `tests/ai/real_unknown_mention_memo.json`, sortie unknown.
- Cahier des charges : `tests/ai/real_cdc_not_invoice.json`, sortie unknown.

## Limites

- Pas de corpus local de factures, contrats ou documents administratifs réels : ces dossiers ne contiennent qu’un `.gitkeep`.
- Le seul score public est FUNSD, formulaires, EasyOCR, CER environ 0,56.
- Tesseract du jour ne porte que sur des fixtures synthétiques propres.
- Le français n’est pas validé.
- LayoutLM a fait une passe avant, sans extraction de champs. Donut, Llama et Mistral n’ont pas produit de texte.
- Qwen n’a pas été réinterrogé depuis le stockage F: pendant cette mesure de RAM.
- Les scores de classification et d’extraction viennent de preuves antérieures, sur un très petit échantillon.

## Conformité, état honnête

| Exigence | État |
| --- | --- |
| OCR | EasyOCR déjà mesuré sur FUNSD. Tesseract mesuré aujourd’hui sur 6 fixtures. PaddleOCR : une fixture antérieure seulement |
| Classification quatre catégories | preuves stockées, accuracy 7/7 sur cet échantillon, pas un banc public |
| Extraction JSON | preuves stockées ; deux champs `important_information` inexacts |
| Document AI | LayoutLM : une passe antérieure. Donut : non exécuté |
| LLM local | Qwen déjà testé auparavant. Llama et Mistral non exécutés |
| Métriques | CER/WER Tesseract du jour, et scores recalculés depuis les preuves. Rien n’a été inventé |

## Fichiers livrés

- `tests/ai/run_final_eval_2026_12_18.py`
- `F:\idp-data\results\ocr_tesseract_synthetic_2026-12-18.json`
- `F:\idp-data\results\scores_from_stored_proofs_2026-12-18.json`
- `reports/SOUTENANCE_AI_DS_18_12_2026.md`

Les 53 tests légers n’ont pas été relancés : le pipeline n’a pas été modifié dans cette passe.
