# Bilan IA et data science — 10 décembre 2026

Contrôle du 10 décembre 2026. La mesure d’ouverture est sous 3500 Mo de RAM physique libre : aucun modèle lourd n’a été téléchargé ni chargé. Les JSON de preuves déjà présents n’ont pas été réécrits. Le score FUNSD des 50 images de test n’a pas été recalculé : CER 0.5569094704946305, WER 0.7694541964481126 (`tests/ai/funsd_test50_original_pixels.json`, `full_dataset_computed` faux). Le bilan du 9 décembre est conservé.

Statuts utilisés : terminé et testé, partiellement terminé, non implémenté, bloqué.

## Mesures

Mémoire physique libre, `Win32_OperatingSystem.FreePhysicalMemory`. Total visible : 16024,3 Mo.

| Moment | RAM libre | F: libre | C: libre |
| --- | --- | --- | --- |
| Début, 2026-12-10 19:00:27, avant tout chargement | 1585,2 Mo (1 623 268 Ko) | 47 404 580 864 octets (44,15 Go) | 13 977 944 064 octets (13,02 Go) |
| Fin, 2026-12-10 19:28:39, après les tests unitaires | 4270,7 Mo (4 373 152 Ko) | 47 404 568 576 octets (44,15 Go) | 13 940 723 712 octets (12,98 Go) |

La mesure d’ouverture est sous 3500 Mo. Cette branche interdit PaddleOCR, LayoutLM, Donut, Llama et Mistral, puis demande d’écrire le bilan et de s’arrêter. La mesure de fin est remontée à 4270,7 Mo. Cette remontée n’a pas servi à ouvrir un chargement : la consigne de la branche d’ouverture est de s’arrêter après le lot léger. Un essai ultérieur devra remesurer la RAM au moment du chargement. F: reste au-dessus de la réserve de 10 Go. Aucun fichier de modèle n’a été écrit.

Aucun wheel Paddle, aucun poids Hugging Face et aucun `ollama pull` n’ont été écrits. `OLLAMA_MODELS` est vide dans le processus. Les modèles Ollama déjà là sont dans `C:\Users\info\.ollama\models`. Le serveur répond sur `127.0.0.1:11434` et ne liste que `qwen2.5:1.5b` (986 061 892 octets). Le service n’a pas été redémarré. `F:\idp-models\ollama` n’a pas été créé : un pull sans redémarrage écrirait encore dans `C:\Users\info\.ollama\models`.

Python utilisé : 3.11.9, `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`. Torch n’a pas été réinstallé. Pas de LLM cloud. Pas de GPU. Le PATH global et les variables utilisateur ou machine n’ont pas été modifiés. Pour le processus de test seulement : `HF_HOME=F:\idp-models\huggingface`, `PIP_CACHE_DIR=F:\pip-cache`, `TEMP=F:\Temp`, `TMP=F:\Temp`.

## Tâches terminées

- Lecture du bilan du 9 décembre seulement, pour savoir ce qui était déjà fait. Les autres audits n’ont pas été réécrits.
- Confirmation que les preuves du 7 et du 8 décembre sont toujours là, dates de modification inchangées.
- Relecture des champs de tête des JSON déjà présents, sans EasyOCR et sans Ollama. Les quatre catégories et les deux `unknown` sont les mêmes que le 9 décembre.
- Pytest unitaire, une seule fois : le cache pytest datait du 2026-12-09 09:48, donc le lot n’avait pas tourné le 10. Résultat : 59 passed. Voir la section des tests.
- Dossiers de stockage créés là où ils manquaient, vides, sans y installer de paquet : `F:\idp-envs`, `F:\idp-cache`, `F:\idp-models\huggingface`, `F:\idp-envs\dl`, `F:\idp-envs\paddle`. Déjà présents : `F:\idp-models` (contient `easyocr`), `F:\idp-data` (contient `funsd`), `F:\pip-cache`, `F:\Temp`, `F:\Tesseract-OCR`.
- Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`.
- Aucun code ajouté. Les garde-fous RAM du 9 décembre sont restés tels quels : PaddleOCR et LayoutLM refusent sous 3500 Mo, Donut sous 5500 Mo (`ai_engine/system_probe.py`, fichiers datés 2026-12-09 09:45).

## Technologies installées et exécutées

| Technologie | Statut | Ce qui a vraiment tourné |
| --- | --- | --- |
| EasyOCR anglais | Partiellement terminé | Déjà exécuté avant cette session. Preuves conservées, dates inchangées. Pas relancé aujourd’hui. Le français n’est pas prêt pour la production. |
| Tesseract 5.5.3 | Partiellement terminé | Comparatif du 2026-12-08 conservé (`tests/ai/tesseract_ocr_compare.json`). Aujourd’hui : le test unitaire seulement, sans nouvelle lecture OCR. |
| Qwen `qwen2.5:1.5b` | Terminé et testé | Déjà exécuté sur la facture ACME. Seule étiquette Ollama installée, revérifiée par `/api/tags`. Pas de nouvel appel aujourd’hui. |
| PaddleOCR | Bloqué | Paquet non installé. `F:\idp-envs\paddle` est un dossier vide. Aucun texte Paddle. |
| LayoutLM | Bloqué | `F:\idp-envs\dl` et `F:\idp-models\huggingface` sont vides. `F:\idp-models\layoutlm` absent. Poids attendus : 453 093 832 octets. Aucun passage. |
| Donut | Bloqué | Mêmes dossiers vides. Poids attendus : 809 168 699 octets. Seuil de chargement : 5500 Mo. Aucun passage. |
| Llama `llama3.2:1b` | Bloqué | Étiquette absente. Non tirée. |
| Mistral `mistral:7b` | Bloqué | Étiquette absente. Non tirée. Seuil : plus de 8000 Mo libres au moment du chargement. |

Une classe ou un dossier vide n’est pas compté comme une exécution.

## Résultats de tests

Commande, le 10 décembre 2026, une fois :

```text
C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe -m pytest
  tests/ai/test_ollama_model_choice.py
  tests/ai/test_classification_cues.py
  tests/ai/test_chunk_merge.py
  tests/ai/test_empty_invoice_outcome.py
  tests/ai/test_ocr_language.py
  tests/ai/test_max_pages.py
  tests/ai/test_metrics.py
  tests/ai/test_tesseract_engine.py
  tests/ai/test_document_ai_availability.py
  tests/ai/test_schemas_grounding.py
  tests/ai/test_paddle_interface.py
  tests/ai/test_cleaning.py
  tests/ai/test_preprocessing.py
  tests/ai/test_known_ocr_categories.py
  tests/ai/test_heavy_model_guard.py
  -q --tb=line
```

Résultat : **59 passed**, 0 failed, en 3,61 s. Le même avertissement pytest sur `CallSpec2` que le 9 décembre. Il ne concerne pas le pipeline.

Hors de ce lot, volontairement : tests réels EasyOCR+Qwen, FUNSD, et toute nouvelle inférence. Leurs JSON existants restent la preuve.

Catégories relues sur les JSON déjà stockés. Dates de fichier inchangées (2026-12-07). Moteur OCR `easyocr`, modèle `qwen2.5:1.5b`, analyse de document `not_run`, statut `partial` :

| Fichier | Type final |
| --- | --- |
| `tests/ai/real_invoice_after_classifier.json` | invoice |
| `tests/ai/real_generated_contract_after_classifier.json` | contract |
| `tests/ai/real_generated_form_after_classifier.json` | form |
| `tests/ai/real_generated_administrative_after_classifier.json` | administrative |
| `tests/ai/real_cdc_classification_after.json` | unknown |
| `tests/ai/real_unknown_mention_memo.json` | unknown |

Le cahier des charges réel reste `unknown`. Il n’a pas été forcé en `administrative`. Le mémo qui cite des factures reste `unknown`. Quatre catégories seulement, plus `unknown`. Les PDF contrat, formulaire et administratif sont des fixtures générées du projet : ce n’est pas un score de corpus public.

Facture ACME déjà extraite (`tests/ai/real_invoice_default_qwen.json`, fichier non modifié) : fournisseur ACME SA, numéro FAC-001, date 2026-12-05, `due_date` null, 10000 / 2000 / 12000, EUR. Document AI `not_run`, donc statut `partial`.

## Exigences du CDC satisfaites

- LLM local par défaut : `qwen2.5:1.5b` via Ollama sur `127.0.0.1:11434`. Pas de cloud. Preuve antérieure conservée : `tests/ai/real_invoice_default_qwen.json`.
- Lecture OCR anglaise de la facture ACME par EasyOCR, et comparaison déjà faite avec Tesseract sur deux fixtures (`tests/ai/tesseract_ocr_compare.json`).
- Quatre schémas : facture, contrat, formulaire, document administratif. Relecture du jour conforme aux JSON existants.
- Entrée publique inchangée : `process_document(file_path: str)`. Aucune modification de `ai_engine/pipeline.py` (date 2026-12-07 22:27).
- Document AI non exécuté : le pipeline reste `partial` sur ces preuves.
- FUNSD : score officiel des 50 images de test, pixels d’origine, inchangé. `full_dataset_computed` reste faux.

## Exigences partielles

- EasyOCR : l’anglais a lu la facture, les fixtures et FUNSD lors des sessions précédentes. Le français n’est pas prêt pour la production.
- Tesseract : deux fixtures du projet, pas un jeu public. Le moteur est sélectionnable ; le défaut reste EasyOCR.
- Quatre catégories : démontrées sur les fixtures du projet et sur la facture ACME. Aucun corpus public de contrats, formulaires ou documents administratifs n’a été scoré.
- Extraction Qwen : la facture ACME est ancrée dans la preuve du 7 décembre. Pas de nouvel appel LLM aujourd’hui.
- Évaluation OCR : le score FUNSD 50 images existe et n’a pas été recalculé. Pas de score LLM sur ces 50 images.
- Structuration : JSON par schéma. Pas de sortie LayoutLM ni Donut.

## Blocages

Les cinq technologies ci-dessous sont bloquées par la RAM d’ouverture, pas par un refus d’autorisation. Début : 1585,2 Mo libres. Seuil pour ouvrir un chargement : 3500 Mo. Elles n’ont pas été téléchargées « pour plus tard ». La mesure de fin, 4270,7 Mo, est notée et n’a pas déclenché de chargement dans cette session.

| Technologie | Mesure qui bloque | État des fichiers |
| --- | --- | --- |
| PaddleOCR | RAM d’ouverture 1585,2 Mo, sous 3500 Mo | Dossier `F:\idp-envs\paddle` créé vide. Wheel prévu : paddlepaddle 2.6.2 plus paddleocr 2.8.1. Non installé. Aucun OCR de page. |
| LayoutLM | Même RAM d’ouverture, sous 3500 Mo | `F:\idp-envs\dl` vide. `pytorch_model.bin` 453 093 832 octets absent. `F:\idp-models\layoutlm` absent. |
| Donut | RAM d’ouverture sous 3500 Mo, et sous le seuil propre de 5500 Mo | `pytorch_model.bin` 809 168 699 octets absent. `F:\idp-models\donut` absent. |
| Llama `llama3.2:1b` | RAM d’ouverture sous 3500 Mo. Au chargement il faudrait au moins 4000 Mo et un pull qui écrit sur `F:\idp-models\ollama`. | Étiquette absente de `/api/tags`. `OLLAMA_MODELS` vide. Service non redémarré. Non tiré. |
| Mistral `mistral:7b` | RAM très en dessous de 8000 Mo, à l’ouverture comme à la fin (4270,7 Mo). | Même blocage Ollama que Llama. Non tiré. |

F: avait 44,15 Go libres au début et à la fin (écart de 12 288 octets, création des dossiers vides). La réserve de 10 Go après téléchargement restait tenable pour un seul de ces fichiers. Le téléchargement n’a pas été lancé.

C: est passé de 13,02 Go à 12,98 Go libres. Ce bilan n’a pas écrit de modèle sur C:.

## Fichiers de preuve

Preuves antérieures, non écrasées, dates de modification inchangées :

- `tests/ai/real_invoice_default_qwen.json`
- `tests/ai/real_invoice_after_classifier.json`
- `tests/ai/real_invoice_png_after_classifier.json`
- `tests/ai/real_generated_contract_after_classifier.json`
- `tests/ai/real_generated_form_after_classifier.json`
- `tests/ai/real_generated_administrative_after_classifier.json`
- `tests/ai/real_cdc_classification_after.json`
- `tests/ai/real_unknown_mention_memo.json`
- `tests/ai/tesseract_ocr_compare.json`
- `tests/ai/funsd_test50_original_pixels.json`
- `tests/ai/last_real_run.json` et les autres `real_*.json` / `funsd_*.json` déjà présents
- Bilan précédent : `reports/FINAL_BILAN_AI_DS_09_12_2026.md`

Preuve nouvelle de cette session :

- Ce rapport : `reports/FINAL_BILAN_AI_DS_10_12_2026.md`
- Sortie pytest du 10 décembre : 59 passed, 0 failed, 3,61 s. Pas de nouveau JSON d’inférence.

Il n’y a pas de JSON d’inférence Paddle, LayoutLM, Donut, Llama ou Mistral daté du 2026-12-10 : ces processus n’ont pas produit de sortie.

## Reprise du 10 décembre 2026, essai PaddleOCR

Mesure de cette reprise, avant tout téléchargement : FreePhysicalMemory 4 107 192 Ko, soit 4010,9 Mo. F: 47 352 127 488 octets libres. C: 13 938 036 736 octets libres. 4010,9 Mo est au-dessus de 3500 Mo et sous 5500 Mo : un seul essai, PaddleOCR. LayoutLM, Donut, Llama et Mistral ne sont pas lancés.

Installation dans `F:\idp-envs\paddle` (Python 3.11.9) : paddlepaddle 2.6.2 (cp311, win_amd64) et paddleocr 2.8.1. Cache pip et fichiers temporaires sur F:. Modèles d'inférence sur F:, pas dans `C:\Users\info\.paddleocr` (ce dossier n'existe pas) :

- détection : `F:\idp-models\paddleocr\det\en_PP-OCRv3_det_infer`
- reconnaissance : `F:\idp-models\paddleocr\rec\en_PP-OCRv4_rec_infer`
- classificateur d'angle téléchargé, non utilisé pour cette page : `F:\idp-models\paddleocr\cls\ch_ppocr_mobile_v2.0_cls_infer`

Avant le chargement : FreePhysicalMemory 4 026 728 Ko, soit 3932,4 Mo. F: 45 957 455 872 octets. Le chargement a eu lieu. Une page, `tests/ai/fixtures/sample_invoice_rendered.png`, CPU, `use_angle_cls` faux, `enable_mkldnn` faux. Mémoire physique disponible dans le processus : 4 093 947 904 octets avant l'import, 3 794 939 904 octets après l'OCR.

Sortie réelle, 8 lignes, identique au texte EasyOCR déjà stocké dans `tests/ai/real_invoice_png.json` (EasyOCR non relancé) : INVOICE, Supplier: ACME SA, Invoice number: FAC-001, Invoice date: 2026-12-05, Total before tax: 10000, Tax amount: 2000, Total including tax: 12000, Currency: EUR. `exact_match` vrai. Preuve nouvelle : `tests/ai/paddle_invoice_2026-12-10.json`. Le moteur par défaut reste EasyOCR anglais et qwen2.5:1.5b. Aucun code du pipeline modifié. FUNSD non recalculé. Les 59 tests n'ont pas été relancés.

Après libération du processus : FreePhysicalMemory 4 212 156 Ko, soit 4113,4 Mo. F: 45 904 986 112 octets, au-dessus de la réserve de 10 Go. C: 13 920 903 168 octets. Pas de cache `.paddleocr` ni `.paddle` sous `C:\Users\info`.


## Complément — reprise du 2026-12-10, 19:31 à 19:58

Ce complément corrige la phrase précédente pour PaddleOCR seulement. LayoutLM, Donut, Llama et Mistral n’ont toujours pas produit de sortie.

La reprise a mesuré 4010,9 Mo de RAM libre, puis 4259,3 Mo avant le téléchargement des modèles. Un seul essai a été lancé.

PaddleOCR a été installé et exécuté :

- Environnement : `F:\idp-envs\paddle`
- Versions : `paddlepaddle` 2.6.2 et `paddleocr` 2.8.1
- Modèles sur F: : détection `en_PP-OCRv3_det_infer`, reconnaissance `en_PP-OCRv4_rec_infer`, classification `ch_ppocr_mobile_v2.0_cls_infer`, sous `F:\idp-models\paddleocr`
- Image : `tests/ai/fixtures/sample_invoice_rendered.png`, une page, CPU, sans GPU
- RAM physique disponible avant l’import : 4 093 947 904 octets. Après l’OCR : 3 794 939 904 octets
- Preuve : `tests/ai/paddle_invoice_2026-12-10.json`, champ `executed` à true

Texte produit, identique au texte EasyOCR déjà enregistré dans `tests/ai/real_invoice_png.json` (EasyOCR n’a pas été relancé) :

```
INVOICE
Supplier: ACME SA
Invoice number: FAC-001
Invoice date: 2026-12-05
Total before tax: 10000
Tax amount: 2000
Total including tax: 12000
Currency: EUR
```

`comparison.exact_match` vaut true. Ce résultat concerne cette fixture. Ce n’est pas une validation sur un corpus public. Le moteur par défaut du pipeline reste EasyOCR anglais.

La session s’est ensuite arrêtée sur une erreur `resource_exhausted`, après l’écriture du JSON et avant la mise à jour de ce rapport. LayoutLM, Donut, Llama `llama3.2:1b` et Mistral `mistral:7b` n’ont pas été lancés dans cette reprise. Le score FUNSD n’a pas été recalculé.

Le processus Paddle, lui, s’était déjà terminé avec le code 0. Le JSON `tests/ai/paddle_invoice_2026-12-10.json` était écrit (4 846 octets, 10/12/2026 19:57:35). Ce paragraphe et la section « Reprise du 10 décembre 2026, essai PaddleOCR » ci-dessus sont la mise à jour du rapport. Après coup : FreePhysicalMemory 4 212 156 Ko (4113,4 Mo), F: 45 904 986 112 octets, C: 13 920 903 168 octets. Pas de dossier `C:\Users\info\.paddleocr`.

## Sélecteur optionnel — 2026-12-10

PaddleOCR a été installé et exécuté une fois. Preuve : `tests/ai/paddle_invoice_2026-12-10.json` (`executed` true, `engine` paddleocr, `comparison.exact_match` true). Le texte de cette fixture est le même que celui d’EasyOCR dans `tests/ai/real_invoice_png.json`. Cette correspondance vaut pour cette page seulement.

Statut : **partiellement terminé**. Une fixture a été lue. PaddleOCR n’est pas validé comme moteur général.

Limites :

- Une page fixture, pas un corpus public.
- L’exécution réelle a eu lieu dans `F:\idp-envs\paddle` (paddlepaddle 2.6.2, paddleocr 2.8.1), pas dans l’interpréteur du projet `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`. Ce Python n’a pas le paquet `paddleocr`.
- Le défaut reste EasyOCR anglais et `qwen2.5:1.5b`. `AI_OCR_ENGINE` absent dans le processus de test. `process_document` appelle `extract_text(prepared)` et ne démarre pas le venv `F:`.
- La sélection explicite est le nom `paddleocr` (`AI_OCR_ENGINE` ou `build_engine("paddleocr")`). Elle délègue à `PaddleOCREngine`. L’import de `paddleocr` reste dans `extract_page`, après le contrôle de paquet et le seuil de RAM. Importer `ai_engine.pipeline` ne charge pas paddle.
- Paquet absent : erreur `PaddleOCR is not installed in this Python interpreter. No text was generated.` Texte vide, aucune ligne inventée.
- L’adaptateur du projet, s’il trouvait le paquet, appellerait `PaddleOCR(use_angle_cls=True, lang="en", use_gpu=False, show_log=False)` sans `det_model_dir` ni `rec_model_dir`. Il ne rejoue pas la commande de la preuve, qui a utilisé les dossiers sous `F:\idp-models\paddleocr` et `use_angle_cls` faux. Cet appel n’a pas été exécuté dans l’interpréteur du projet.
- Pas de français Paddle testé (`lang="en"` dans l’adaptateur). Pas de score FUNSD Paddle. CER 0.5569094704946305 et WER 0.7694541964481126 inchangés.
- Le champ public `ocr_comparison` de `process_document` reste `not_run`. La comparaison de la fixture est dans le JSON de preuve, pas dans ce champ.

La ligne « PaddleOCR / Bloqué » du tableau d’ouverture décrit l’interpréteur du projet au début de la journée. Elle ne remplace pas le statut de la fixture ci-dessus.

Tests de cette vérification, sans chargement de modèle : le sous-ensemble demandé, 16 passed, 0 failed, 1,17 s. Le module `paddle_ocr_engine.py` étant partagé, le lot unitaire rapide déjà connu a aussi été relancé : 65 passed, 0 failed, 3,02 s (les 59 d’origine, plus 6 tests dans `tests/ai/test_paddle_interface.py`). Ces tests ont contrôlé l’absence de `paddle`, `paddleocr` et du paquet `easyocr` dans `sys.modules`. Pas de FUNSD, pas d’EasyOCR réel, pas d’appel Ollama.

## Essai LayoutLM — 2026-12-10, soir

Racine utilisée : `C:\Users\info\Intelligent-Document-Processing`. F: n’a pas de copie courante du projet. Les noms `F:\Intelligent-Document-Processing`, `F:\idp` et `F:\IDP` sont absents. `F:\idp-backup\ai-before-funsd` est une sauvegarde du 7 décembre, sans dossier `reports`. Le code reste sur C:. Les poids, le venv et les JSON de cette reprise sont sur F:.

Mesures de cette reprise, `Win32_OperatingSystem.FreePhysicalMemory`. Total visible inchangé : 16024,3 Mo.

| Moment | RAM libre | F: libre | C: libre |
| --- | --- | --- | --- |
| Début, avant venv et avant téléchargement | 4371,2 Mo | 45 694 558 208 octets | 13 784 072 192 octets |
| Avant création de `F:\idp-envs\dl` | 4497,9 Mo | — | — |
| Avant le téléchargement des poids | 4393,7 Mo | 45 428 654 080 octets | — |
| Après le téléchargement, fichier de 453 093 832 octets écrit | — | 44 974 841 856 octets | — |
| Immédiatement avant l’import LayoutLM | 3099,7 Mo (3 174 068 Ko) | 44 869 869 568 octets | — |
| Fin, après les tests légers | 3152,3 Mo (3 227 952 Ko) | 44 764 925 952 octets | 13 372 440 576 octets |

4371,2 Mo est entre 3500 et 5499 : un seul essai autorisé, LayoutLM. Donut, Llama et Mistral ne sont pas lancés. Au moment de l’import, la RAM est à 3099,7 Mo, sous 3500. L’import n’a pas eu lieu. Pas de second essai.

F: reste au-dessus de la réserve de 10 Go après le téléchargement (44 974 841 856 octets libres). Torch n’a pas été réinstallé : `2.13.0+cpu` vient du Python 3.11.9, visible dans le venv par `include-system-site-packages`. Paquets ajoutés seulement dans `F:\idp-envs\dl` : transformers 4.46.3, tokenizers 0.20.3, huggingface-hub 0.26.5, safetensors 0.4.5. Cache pip et temporaires : `F:\pip-cache`, `F:\Temp`. `HF_HOME=F:\idp-models\huggingface` pour ce processus seulement.

Poids écrits, non chargés : `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased\pytorch_model.bin`, 453 093 832 octets, taille attendue exacte. Manifeste : `F:\idp-data\results\layoutlm_download_2026-12-10.json`. Le passage avant n’a pas produit de tokens, de boîtes ni de logits. Preuve du blocage : `F:\idp-data\results\layoutlm_one_page_2026-12-10.json` (`executed` false, `status` blocked). OCR non relancé. Image prévue, non lue par le modèle : `tests/ai/fixtures/sample_invoice_rendered.png`.

| Technologie | Statut de cette reprise | Sortie |
| --- | --- | --- |
| LayoutLM | Bloqué à l’import | Poids sur F:. Aucun forward pass. |
| Donut | Non lancé | Seuil 5500 Mo. Bande d’ouverture : un seul essai LayoutLM. |
| Llama `llama3.2:1b` | Non lancé | Pas de pull. `F:\idp-models\ollama` absent. Ollama non redémarré. |
| Mistral `mistral:7b` | Non lancé | Seuil 8000 Mo. Pas de pull. |
| PaddleOCR | Inchangé, partiellement testé | Fixture déjà prouvée. Pas relancé. |

Le défaut reste EasyOCR anglais et `qwen2.5:1.5b`. Le pipeline n’appelle pas LayoutLM à la place d’EasyOCR. Importer le service document ne charge pas `transformers`, `torch`, `paddle` ni `paddleocr`. Si les deux dossiers de poids sont absents, le motif dit que les poids sont absents et qu’aucun texte n’est inventé. Si le fichier de 453 093 832 octets est présent mais que `transformers` manque dans l’interpréteur du projet, le statut reste `unavailable`, `executed` false, et `weights_dir` pointe vers `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased`. `F:\idp-models\layoutlm` n’existe toujours pas. Donut reste sans poids.

Code touché pour cet état, sans chargement de modèle : `ai_engine/document_ai/layoutlm_engine.py`, `ai_engine/document_ai/common.py`, `tests/ai/test_document_ai_availability.py`.

Tests légers, interpréteur du projet, une fois : `pytest tests/ai/test_document_ai_availability.py tests/ai/test_heavy_model_guard.py` — **9 passed**, 0 failed, 2,46 s. Le lot des 65 tests n’a pas été relancé. FUNSD non recalculé : CER 0.5569094704946305, WER 0.7694541964481126. Pas de LLM cloud. Pas de score de dataset LayoutLM.
