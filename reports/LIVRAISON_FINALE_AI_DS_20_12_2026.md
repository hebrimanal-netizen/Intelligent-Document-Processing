# Livraison finale IA et Data Science — 20 décembre 2026

Racine : `F:\Intelligent-Document-Processing`. Python 3.11.9. Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`. Quatre catégories officielles : `invoice`, `contract`, `form`, `administrative`. `unknown` est un refus. Les champs absents restent `null`. Aucune preuve historique n’a été réécrite. Aucun fichier n’a été supprimé. `F:\idp-envs` n’a pas été déplacé. Les jonctions `F:\IDP-Workspace` et `environments` sont intactes. Aucun processus n’a été fermé. Le fichier d’échange et le registre n’ont pas été modifiés. `backend/`, `frontend/` et `automation/` n’ont pas été touchés. Rien n’a été écrit sur C: ni D:.

Cette livraison n’est pas à 100 %. Donut et Mistral n’ont pas tourné. Aucun fine-tuning n’a été fait.

## Mesures

Mesure RAM : `Win32_OperatingSystem.FreePhysicalMemory`.

| Moment | RAM libre | F: libre |
| --- | ---: | ---: |
| Début de cette mission | 4 048,96 Mo | 17 562 255 360 octets |
| Avant pull Llama | 4 073,82 Mo | 17 562 255 360 octets |
| Après pull Llama, avant premier essai de chargement | 3 843,04 Mo | 16 240 291 840 octets |
| Avant chargement Llama, RAM revenue au-dessus de 4 000 | 4 137,62 Mo | 16 240 242 688 octets |
| Fin | 4 078,68 Mo | 16 240 218 112 octets |

La réserve de 10 Go est tenue. Volume F: déjà signalé `HealthStatus=Warning`. Aucun `chkdsk`.

Ollama : `ollama.exe` PID 8336, démarré 13:55:56, toujours en cours. `ollama list` a lu le manifeste `F:\Intelligent-Document-Processing\models\ollama\manifests\registry.ollama.ai\library\qwen2.5\1.5b`. Les manifestes C: et `F:\idp-models\ollama` n’ont pas bougé à ce `list`.

## Technologies déjà en place, non réinstallées

| Technologie | Preuve | État |
| --- | --- | --- |
| EasyOCR | `ai_engine/config.py` → `F:\Intelligent-Document-Processing\models\easyocr` | déjà exécuté, non relancé |
| PaddleOCR | `ai_engine/ocr/paddle_ocr_engine.py` → `models\paddleocr` | déjà exécuté, non relancé |
| Tesseract | `F:\Tesseract-OCR\tesseract.exe` | déjà exécuté, non relancé |
| LayoutLM | `F:\idp-data\results\layoutlm_inference_2026-12-12.json` et copie `results\layoutlm_inference_2026-12-12.json` | `executed` true, 1 332 octets, 12/12/2026 19:38:32. Pas de nouvelle forward. Tête de classification absente : `results\layoutlm_classification_head_2026-12-12.json` |
| Qwen `qwen2.5:1.5b` | `results\qwen_from_f_2026-12-20.json` | `executed` true, 13:57:36, stockage `models\ollama`. Non relancé. |
| Comparaison OCR 20/12 | `results\ocr_compare_2026-12-20.json` | déjà présente, 13:30:47. Non recalculée. CER moyen espaces normalisés : Tesseract 0.0024242424242424242, EasyOCR 0.04324012392463468, PaddleOCR 0.01588784808999625 |

## Technologies manquantes, cette fois

### Donut — non téléchargé, non inféré

RAM de fin 4 078,68 Mo, sous 5 500 Mo. Poids absents de `models\huggingface\naver-clova-ix-donut-base`. Le téléchargement n’a pas commencé. `sentencepiece` est absent du venv `F:\idp-envs\dl` ; il n’a pas été installé, faute de RAM pour la suite. Preuve : `results\donut_inference_2026-12-20_final.json`, `executed` false.

### Llama `llama3.2:1b` — pull et une inférence

Pull autorisé : RAM 4 073,82 Mo ≥ 4 000, Ollama lisait `models\ollama`, Qwen listé, F: restait au-dessus de 10 Go après 1,3 Go. Destination réelle : `F:\Intelligent-Document-Processing\models\ollama\manifests\registry.ollama.ai\library\llama3.2\1b`. Blob `sha256-74701a8c35f6c8d9a4b91f3f3497643001d63e0c7a84e085bed452548fa88d45`, 1 321 082 688 octets. Aucun manifeste Llama sur C: ni dans `F:\idp-models\ollama`.

Après le pull, la RAM est tombée à 3 843,04 Mo. Le chargement a été refusé tant que la RAM restait sous 4 000 Mo. Plus tard, RAM 4 137,62 Mo : une inférence a été lancée. Le LastAccess du blob projet est passé de 14:27:15 à 14:37:15. Réponse brute : fournisseur ACME SA, numéro FAC-001, date 2026-12-05, devise EUR ; les trois totaux sont `null`. Durée 9,185 s. `keep_alive` 0, puis `ollama stop llama3.2:1b`. `ollama ps` vide. Qwen toujours listé. Défaut du pipeline inchangé.

Preuve : `results\llama_inference_2026-12-20_final.json`, `executed` true.

Cette inférence n’est pas un fine-tuning. Le prompt n’a pas été modifié pour le pipeline.

### Mistral `mistral:7b` — non pull, non inféré

RAM 4 078,68 Mo, sous 8 000 Mo. Tag absent. Preuve : `results\mistral_inference_2026-12-20_final.json`, `executed` false.

## Entraînements refusés

Aucun entraînement n’a été lancé.

- FUNSD : 149 images d’entraînement, 50 de test, 20 noms de validation déjà listés dans `datasets\forms\funsd\validation_from_training.json`. Les 20 restent dans `training_data`. Les 50 images de test n’ont servi à aucun réglage ni entraînement.
- SROIE, CORD, RVL-CDIP, CUAD : non téléchargés.
- LayoutLM : RAM sous 5 500 Mo, torch CPU `2.13.0+cpu`, seul adaptateur vu `Intel(R) UHD Graphics`, pas de tête de classification dans `pytorch_model.bin`. Un fine-tuning CPU n’a pas été commencé.
- Donut : poids absents, RAM sous 5 500 Mo, pas de GPU CUDA. Pas d’entraînement.
- Classifieur des 4 catégories : les fixtures officielles sont au nombre de quatre, en partie synthétiques. Impossible de séparer train/val/test sans fuite. Aucun entraînement n’a été présenté comme une évaluation.
- OCR : aucun paramètre réglé sur les 50 images de test. Pas de nouvel entraînement OCR.
- Prompts Qwen/Llama : une inférence n’est pas un fine-tuning.

## Pipeline

Contrôle live sans OCR ni LLM : `results\pipeline_light_check_2026-12-20_final.json`.

- Fichier absent, type omis → `failed`, `unknown`, texte vide, `extracted_data` `{}`.
- Fichier absent, type `invoice` → `failed`, tous les champs `null`.
- Type `receipt` ou type vide → `failed`, `unknown`.
- `logger.exception` écrit encore une trace pour un fichier absent ; l’appelant reçoit quand même le JSON `failed`.

Les fixtures PDF, image, vide et incomplet n’ont pas été relues par OCR aujourd’hui. Les preuves du 07/12 restent la référence, fichiers datés 07/12/2026, non réécrits :

- PDF facture : `tests\ai\real_invoice_after_classifier.json`
- Image facture : `tests\ai\real_invoice_png_after_classifier.json`
- Vide : `tests\ai\real_empty_document.json` — `failed`, texte vide, `unknown`
- Refus : `tests\ai\real_unknown_mention_memo.json` et `tests\ai\real_cdc_not_invoice.json`

Les fixtures `tests\ai\fixtures\` ont gardé leurs dates du 07/12/2026 après les tests.

## Classification et extraction

Scores recalculés depuis les JSON déjà stockés et la vérité déjà écrite dans `results\scores_from_stored_proofs_2026-12-18.json`. Nouveau fichier : `results\scores_from_stored_proofs_2026-12-20_final.json`. Le classifieur n’a pas été rappelé. Le JSON du 18/12 n’a pas été réécrit.

Synthétique, quatre catégories officielles, quatre fixtures :

- accuracy 1.0
- invoice, contract, form, administrative : precision 1.0, recall 1.0, F1 1.0
- matrice de confusion : un vrai positif par catégorie, aucun hors diagonale

Refus synthétiques `unknown` : document vide et mémo, tous deux restés `unknown`. Hors des quatre catégories.

Réel : le seul document réel étiqueté dans cette vérité est le cahier des charges, `unknown`, resté `unknown`. Aucune accuracy réelle à quatre catégories n’a été calculée, faute de gold réel invoice/contract/form/administrative.

Extraction synthétique, exact match par champ, `field_scores` :

- facture : precision 1.0, recall 1.0, F1 1.0
- contrat : precision 0.8333333333333334, recall 0.8333333333333334, F1 0.8333333333333334 ; écart `important_information`
- formulaire : precision 1.0, recall 0.75, F1 0.8571428571428571 ; `important_information` `null`
- administratif : precision 1.0, recall 1.0, F1 1.0
- exact match champs : 21 / 23, soit 0.9130434782608695. Les `null` identiques comptent dans ce ratio ; `field_scores` ne les compte pas comme vrais positifs.

Extraction réelle : non calculée. Aucun gold de champs n’est stocké pour le cahier des charges.

Ces chiffres portent sur quatre fixtures générées. Ce n’est pas un banc public.

## Tests

Lot léger, sans EasyOCR, sans PaddleOCR, sans Qwen, sans FUNSD 50 :

`pytest` Python 3.11.9, `PYTHONDONTWRITEBYTECODE=1`, temporaires `F:\Temp\pytest-finale-2026-12-20` : **80 passed**, 0 failed, 8,53 s.

Fichiers : `test_metrics.py`, `test_schemas_grounding.py`, `test_empty_invoice_outcome.py`, `test_classification_cues.py`, `test_chunk_merge.py`, `test_paddle_interface.py`, `test_ocr_language.py`, `test_heavy_model_guard.py`, `test_local_weights_not_loaded.py`, `test_document_ai_availability.py`, `test_ollama_model_choice.py`, `test_tesseract_engine.py`, `test_cleaning.py`, `test_preprocessing.py`, `test_max_pages.py`, `test_known_ocr_categories.py`, `test_funsd_loader.py`, `test_funsd_validation_split.py`.

Les tests lourds `test_real_invoice.py`, `test_real_empty_and_unknown.py`, `test_latin_sample_ocr.py`, `test_funsd_ocr_subset.py`, `test_real_cdc.py` n’ont pas été relancés. Les JSON de référence du 07/12 ont gardé leurs dates.

Aucun échec réel à corriger. Aucun code pipeline modifié dans cette mission.

## Guide d’exécution

Interpréteur : `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`.

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:TEMP = "F:\Temp"
$env:TMP = "F:\Temp"
$env:EASYOCR_MODEL_DIR = "F:\Intelligent-Document-Processing\models\easyocr"
$env:HF_HOME = "F:\Intelligent-Document-Processing\models\huggingface"
$env:OLLAMA_MODELS = "F:\Intelligent-Document-Processing\models\ollama"
cd F:\Intelligent-Document-Processing
```

Vérifier Ollama : `ollama list` doit montrer `qwen2.5:1.5b`. Le serveur actuel lit `F:\Intelligent-Document-Processing\models\ollama`.

Tests légers : la commande pytest ci-dessus, sans les fichiers lourds.

PaddleOCR : `F:\Intelligent-Document-Processing\environments\paddle\Scripts\python.exe`, jonction vers `F:\idp-envs\paddle`.

LayoutLM / Donut : `F:\Intelligent-Document-Processing\environments\dl\Scripts\python.exe`. Ne pas lancer Donut tant que les poids sont absents ou que la RAM est sous 5 500 Mo.

## Intégration `process_document`

```python
from ai_engine import process_document

result = process_document(r"F:\Intelligent-Document-Processing\tests\ai\fixtures\sample_invoice.pdf")
# document_type omis : qwen2.5:1.5b choisit le schéma
# ocr_engine omis : EasyOCR anglais
```

`process_document(file_path, document_type=None, ocr_engine=None)` renvoie un dictionnaire JSON. Un type hors liste échoue. Un fichier absent donne `failed`. Un document vide donne `failed`, texte vide, `unknown`. Les champs absents restent `null`. LayoutLM et Donut ne sont pas dans le chemin par défaut.

Le backend FastAPI n’est pas dans cette racine. L’exemple de `ai_engine/README.md` n’est pas branché.

## Limites

- Donut n’a pas tourné : RAM sous 5 500 Mo, poids absents.
- Mistral n’a pas tourné : RAM sous 8 000 Mo.
- Llama a tourné une fois ; les totaux de la facture sont revenus `null`. Ce n’est pas le défaut du pipeline.
- LayoutLM n’a pas de tête de classification. Aucun fine-tuning.
- Les scores de classification et d’extraction portent sur des fixtures synthétiques, plus un refus réel.
- FUNSD 50 n’a pas été rescoré aujourd’hui. CER EasyOCR déjà stocké : 0.5569094704946305 dans `tests\ai\funsd_test50_original_pixels.json`.
- Qwen n’a pas été relancé : la preuve du 20/12 existait déjà.
- La comparaison OCR du 20/12 n’a pas été refaite.
- `logger.exception` trace encore un fichier absent.
- F: signale encore un spot fix.

## Fichiers nouveaux de cette mission

- `results\llama_inference_2026-12-20_final.json`
- `results\donut_inference_2026-12-20_final.json`
- `results\mistral_inference_2026-12-20_final.json`
- `results\pipeline_light_check_2026-12-20_final.json`
- `results\scores_from_stored_proofs_2026-12-20_final.json`
- `reports\LIVRAISON_FINALE_AI_DS_20_12_2026.md`

## Suite du 20 décembre 2026, YAKE, Donut, Mistral

Cette suite n’a pas refait la centralisation, SHA-256, Qwen, Llama, la comparaison OCR du 20/12, LayoutLM 12/12. Les preuves historiques n’ont pas été réécrites. Aucun processus n’a été fermé. Rien n’a été écrit sur C: ni D: : `yake` est absent de `C:\Users\info\AppData\Local\Programs\Python\Python311\Lib\site-packages`.

Mesure de fin : RAM **4 126,87 Mo**, F: libre **16 149 450 752 octets**. Réserve de 10 Go tenue.

### YAKE

Installé avec le Python 3.11.9 du projet, `--target F:\idp-envs\yake`, `PIP_CACHE_DIR=F:\pip-cache`, `TEMP=F:\Temp`. Version `yake-0.7.3`. Fichier réellement importé : `F:\idp-envs\yake\yake\__init__.py`. `numpy` du processus est resté celui du Python projet.

Extracteur : `ai_engine/extraction/keywords.py`. `process_document` ajoute `keywords` après l’OCR. Le défaut reste EasyOCR anglais et `qwen2.5:1.5b`. YAKE ne choisit pas le type. Un mot-clé n’est gardé que s’il est ancré dans le texte source. Texte vide : liste vide, champs facture `null` conservés.

Preuve : `results\yake_keywords_2026-12-20.json`, `executed` true. OCR et Qwen non relancés. Texte anglais : OCR déjà stocké de `tests\ai\real_invoice_after_classifier.json`. Premiers mots-clés anglais : `Total including tax`, `Invoice number`, `Invoice date`, `ACME SA Invoice`. Texte français : gold déjà stocké de `generated_french_note.pdf`. Premier mot-clé français : `Société Générale Date`.

Fichier absent, type `invoice` : `failed`, champs `null`, `keywords` vide.

### Donut

RAM au contrôle 4 052,07 Mo, sous 5 500 Mo. RAM de fin 4 126,87 Mo, toujours sous 5 500 Mo. F: aurait gardé 10 Go après ~809 Mo, mais la RAM interdit le téléchargement. Poids toujours absents de `models\huggingface\naver-clova-ix-donut-base`. `sentencepiece` non installé. Aucune inférence. Preuve : `results\donut_inference_2026-12-20_continue.json`, `executed` false.

### Mistral

RAM 4 052,07 Mo puis 4 126,87 Mo, sous 8 000 Mo. `mistral:7b` absent de `ollama list`. Aucun pull. Aucun autre nom Mistral n’a été tiré à la place. Qwen et Llama restent listés. Ollama lit toujours `models\ollama` : `ollama list` à 14:52:49 a mis à jour le manifeste projet Qwen ; les manifestes C: et `F:\idp-models\ollama` sont restés à 13:55:04 et 13:41:24. Preuve : `results\mistral_inference_2026-12-20_continue.json`, `executed` false.

### Entraînement

Toujours refusé. RAM sous 5 500 Mo. Seul adaptateur vu : `Intel(R) UHD Graphics`. Torch CPU. Pas de tête LayoutLM. FUNSD test 50 non utilisé. Pas de classifieur sur 4 fixtures. Un prompt n’est pas un fine-tuning.

### Tests

Code modifié : `pipeline.py`, `keywords.py`, `test_yake_keywords.py`. Lot léger : **85 passed**, 0 failed, 9,09 s. Temporaires `F:\Temp\pytest-yake-2026-12-20`. Fixtures toujours datées du 07/12/2026.

### Matrice courte

| Exigence | Preuve | État |
| --- | --- | --- |
| YAKE anglais et français | `results\yake_keywords_2026-12-20.json` | exécuté, fichier `F:\idp-envs\yake\yake\__init__.py` |
| YAKE après OCR sans casser le défaut | `process_document` + 85 tests | intégré |
| Donut | `results\donut_inference_2026-12-20_continue.json` | non téléchargé, non inféré |
| Mistral `mistral:7b` | `results\mistral_inference_2026-12-20_continue.json` | non pull, non inféré |
| Qwen / Llama déjà prouvés | preuves précédentes | non relancés |
| Fine-tuning | RAM, CPU, 4 fixtures | refusé |

Cette livraison n’est pas à 100 % : Donut et Mistral n’ont produit aucune sortie.

## Suite du 20 décembre 2026, après déchargement Ollama

YAKE, Qwen, Llama, comparaison OCR, LayoutLM 12/12 et la centralisation n’ont pas été refaits. Leurs preuves n’ont pas été réécrites. `ollama.exe` PID 8336 n’a pas été arrêté. Seuls les tags `qwen2.5:1.5b` et `llama3.2:1b` ont reçu `ollama stop`. Les deux tags restent dans `ollama list`.

### RAM

| Moment | RAM libre |
| --- | ---: |
| Avant déchargement | 3 978,81 Mo (`ollama ps` déjà vide) |
| Après `ollama stop` des deux tags | 3 994,00 Mo |
| Avant téléchargement Donut | 4 042,89 Mo |
| Avant chargement Donut | 4 427,22 Mo |
| Fin | 5 131,96 Mo |

F: libre en fin : **15 315 795 968 octets**. Réserve de 10 Go tenue.

### Donut

Après déchargement, RAM 3 994 Mo ≥ 3 500 et F: gardait 10 Go après 809 Mo. `sentencepiece` 0.2.3 installé dans `F:\idp-envs\dl`. Poids téléchargés vers `F:\Intelligent-Document-Processing\models\huggingface\naver-clova-ix-donut-base`. `pytorch_model.bin` = **809 168 699** octets. Cache C: `models--naver-clova-ix--donut-base` absent. HF_HOME : `F:\Intelligent-Document-Processing\models\huggingface`. Python : `F:\idp-envs\dl\Scripts\python.exe`. Torch `2.13.0+cpu`, CUDA false.

Premier generate, start token `<s>` : `raw_sequence` `<s></s>`. Preuve conservée : `results\donut_inference_2026-12-20_after_unload.json`, `executed` false. Le poids a été lu : LastAccess 15:38:19.

Second generate, jeton du checkpoint `<s_synthdog>` (id 57524), une page `sample_invoice_rendered.png`, CPU, batch 1 : `executed` true. Sortie :

`INVOICE Supplier: ACME SA Invoice number: FAC-001 Invoice date: 2026-12-05 Total before tax: 10000 Tax amount: 2000 Total including tax: 12000 Currency: EUR`

Preuve : `results\donut_inference_2026-12-20_synthdog.json`. LastAccess du poids 15:41:15. Ce n’est pas une extraction de champs ancrée ni une classe de document. `results\donut_inference_2026-12-20_final.json` (blocage RAM 14:38) n’a pas été réécrit.

Le pipeline `process_document` n’appelle toujours pas Donut pour inventer du texte : `analyze_document` laisse Donut `executed` false. Le Python projet n’a pas `transformers`. Les champs facture restent ceux du LLM, `null` si absents.

### Mistral

RAM de fin 5 131,96 Mo, sous 8 000 Mo. `mistral:7b` non téléchargé. Aucun autre tag substitué. Preuve : `results\mistral_inference_2026-12-20_after_unload.json`, `executed` false.

### LayoutLM et entraînement

Preuve 12/12 toujours `executed` true, 1 332 octets, 19:38:32. Pas de nouvelle forward. Adaptateur : `inspect_layoutlm` sans import torch. Pas de fine-tuning : RAM sous 5 500 Mo, CPU seulement, pas de tête de classification. FUNSD test 50 non utilisé.

### Tests

Les tests d’inspection Donut exigeaient encore « weights are absent ». Ils acceptent maintenant le fichier de 809 168 699 octets sans charger le modèle. Lot léger : **85 passed**, 0 failed, 10,28 s. Fixtures inchangées.

### Matrice

| Exigence | Preuve | État |
| --- | --- | --- |
| Donut téléchargé et inféré | `results\donut_inference_2026-12-20_synthdog.json` | `executed` true, texte produit |
| Mistral `mistral:7b` | `results\mistral_inference_2026-12-20_after_unload.json` | non pull, RAM 5 131,96 Mo < 8 000 |
| Pipeline sans champs inventés | `analyze_document` + YAKE + tests | Donut hors extraction par défaut |
| LayoutLM 12/12 | preuve historique | non relancé |

Cette livraison n’est pas à 100 % : Mistral n’a produit aucune sortie.

## Suite du 20 décembre 2026, Donut sur les quatre catégories

YAKE, comparaison OCR, Qwen, Llama, LayoutLM 12/12 et la preuve Donut SynthDoG n’ont pas été refaits. `results\donut_inference_2026-12-20_synthdog.json` n’a pas été réécrit (LastWriteTime 15:41:55). `ollama.exe` n’a pas été arrêté. Les tags `qwen2.5:1.5b` et `llama3.2:1b` ont reçu `ollama stop`. `ollama ps` était déjà vide. Les deux tags restent listés.

### RAM

| Moment | RAM libre |
| --- | ---: |
| Avant `ollama stop` | 4 949,57 Mo |
| Après `ollama stop` | 4 951,49 Mo |
| Avant le generate Donut retenu | 4 669,04 Mo |
| Après chargement Donut | 3 022,57 Mo |
| Contrôle Mistral | 3 537,05 Mo |
| Fin des tests | 3 821,84 Mo |

F: libre en fin : **14 975 287 296 octets**. Réserve de 10 Go tenue.

### Donut, quatre catégories

Les quatre fixtures du 07/12/2026 étaient déjà présentes. Aucun document n’a été fabriqué. Invoice : `sample_invoice_rendered.png`. Contract, form, administrative : PDF existants rendus en mémoire, une page. Un processus CPU, poids `models\huggingface\naver-clova-ix-donut-base`, `pytorch_model.bin` 809 168 699 octets. Jeton du checkpoint `<s_synthdog>` (id 57524) : ce n’est pas une catégorie. SynthDoG n’est pas présenté comme une des quatre catégories.

Un premier generate a planté (`0xC0000005`, Swin forward) après chargement, RAM restante 3 313,98 Mo. Un chargement `low_cpu_mem_usage` a échoué : `accelerate` absent, non installé. Preuve conservée : `results\donut_four_categories_2026-12-20_accelerate_missing.json`. Le generate retenu : un thread, mkldnn désactivé.

Preuve : `results\donut_four_categories_2026-12-20.json`, `executed_count` 4, `status` completed.

| Catégorie | Source | executed | Sortie réelle |
| --- | --- | --- | --- |
| invoice | `sample_invoice_rendered.png` | true | `INVOICE Supplier: ACME SA Invoice number: FAC-001 Invoice date: 2026-12-05 Total before tax: 10000 Tax amount: 2000 Total including tax: 12000 Currency: EUR` |
| contract | `generated_contract.pdf` rendu en mémoire | true | `PROJECT-GENERATED FIXTURE NOT A PUBLIC DATASET CONTRACT Contract title: Service Agreement Parties: ACME SA Parties: Northwind Ltd Contract reference: CTR-2026-14 Start date: 2026-01-01 End date: 2026-12-31 Either party may end the agreement with thirty days notice.` |
| form | `generated_form.pdf` rendu en mémoire | true | `PROJECT-GENERATED FIXTURE NOT A PUBLIC DATASET FORM Form type: Leave Request Field name: Employee name Field value: Ada Lovelace Field name: Department Field value: Research Submit this form before the leave starts.` |
| administrative | `generated_administrative.pdf` rendu en mémoire | true | `PROJECT-GENERATED FIXTURE NOT A PUBLIC DATASET ADMINISTRATIVE DOCUMENT Document category: Residence Certificate Reference: ADM-7781 Date: 2026-03-15 Issuing organization: City Hall This certificate confirms the registered address.` |

Ce n’est pas une extraction de champs ancrée. Le pipeline par défaut n’appelle toujours pas Donut pour inventer du texte.

### Mistral

RAM 3 537,05 Mo, sous 8 000 Mo. `mistral:7b` non téléchargé. Aucun autre tag substitué. `ollama list` : `llama3.2:1b`, `qwen2.5:1.5b`. Preuve : `results\mistral_inference_2026-12-20_four_categories.json`, `executed` false.

### Pipeline

EasyOCR et Qwen n’ont pas été rechargés. Les preuves stockées des quatre catégories ont été lues, pas réécrites. `document_type` : invoice, contract, form, administrative. Champ absent `null` : facture `due_date`, formulaire `important_information`. YAKE exécuté sur le texte OCR stocké : 10 mots-clés ancrés par catégorie. Appel live `process_document` : fichier absent, facture, tous les champs `null`, mots-clés vides ; type `receipt` → `unknown`. Aucun bug réel trouvé. Aucun champ inventé. Aucun code pipeline modifié. Preuve : `results\pipeline_four_categories_yake_2026-12-20.json`, `status` ok.

### Fine-tuning

Refusé. RAM 3 537,05 Mo, sous 5 500 Mo. CPU seulement. Quatre fixtures synthétiques officielles seulement. FUNSD test 50 non utilisé. Pas de tête LayoutLM. Une inférence n’est pas un entraînement. Preuve : `results\finetune_refused_2026-12-20_four_categories.json`.

### Tests

Lot léger, sans EasyOCR, sans PaddleOCR, sans Qwen, sans FUNSD 50 : **85 passed**, 0 failed, 9,09 s. Temporaires `F:\Temp\pytest-four-categories-2026-12-20`. Fixtures toujours datées du 07/12/2026.

### Matrice

| Exigence | Preuve | État |
| --- | --- | --- |
| Donut invoice | `results\donut_four_categories_2026-12-20.json` | executed true |
| Donut contract | même fichier | executed true |
| Donut form | même fichier | executed true |
| Donut administrative | même fichier | executed true |
| Mistral `mistral:7b` | `results\mistral_inference_2026-12-20_four_categories.json` | non pull, RAM 3 537,05 Mo < 8 000 |
| Pipeline quatre catégories + YAKE | `results\pipeline_four_categories_yake_2026-12-20.json` | types autorisés, null, YAKE présent |
| Fine-tuning | `results\finetune_refused_2026-12-20_four_categories.json` | refusé |
| Tests légers | 85 passed | fixtures inchangées |

Cette livraison n’est pas à 100 % : Mistral n’a produit aucune sortie.
