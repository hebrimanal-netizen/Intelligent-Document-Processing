# Livraison IA et Data Science — 20 décembre 2026

Racine : `F:\Intelligent-Document-Processing`. Jonction `F:\IDP-Workspace\project` intacte. Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`. Python 3.11.9. Aucun JSON historique n’a été réécrit. Aucun modèle, dataset, venv ou preuve n’a été supprimé. `backend/`, `frontend/`, bases, Celery et n8n n’ont pas été touchés. Le dossier `backend/` est absent de cette racine. Le registre et le fichier d’échange n’ont pas été modifiés. Aucun processus n’a été fermé. Les bilans antérieurs, dont `BILAN_AI_DS_20_12_2026.md`, n’ont pas été réécrits.

## Ce qui fonctionnait déjà

Le pipeline `process_document` enchaîne déjà validation, prétraitement, OCR, classification, extraction et JSON. Un fichier manquant, un type invalide, un type vide ou un suffixe non pris en charge renvoie un JSON `failed` sans planter l’appelant. Un document vide déjà prouvé reste `failed`, texte vide, type `unknown` : `tests/ai/real_empty_document.json`.

Les quatre catégories officielles sont `invoice`, `contract`, `form` et `administrative`. `unknown` est un refus, pas une cinquième catégorie. Les champs absents restent `null`.

Preuves déjà présentes, non recalculées :

| Expérience | Preuve | Fait lu |
| --- | --- | --- |
| EasyOCR FUNSD 50 | `tests/ai/funsd_test50_original_pixels.json` | CER 0.5569094704946305, WER 0.7694541964481126 |
| PaddleOCR facture, 10/12/2026 | `tests/ai/paddle_invoice_2026-12-10.json` | `executed` true, texte identique à la référence EasyOCR stockée |
| LayoutLM, 12/12/2026 | `F:\idp-data\results\layoutlm_inference_2026-12-12.json` | `executed` true, 1 332 octets, 2026-12-12 19:38:32, pas de tête de classification |
| Tesseract, six fixtures, 18/12/2026 | `F:\idp-data\results\ocr_tesseract_synthetic_2026-12-18.json` | CER moyen 0.0024242424242424242, WER moyen 0.01818181818181818 |

## Intégration backend

Point d’entrée public : `from ai_engine import process_document`.

```python
from ai_engine import process_document

result = process_document(r"F:\Intelligent-Document-Processing\tests\ai\fixtures\sample_invoice.pdf")
# document_type omis : qwen2.5:1.5b choisit le schéma
# ocr_engine omis : EasyOCR anglais
```

`process_document(file_path, document_type=None, ocr_engine=None)` renvoie un dictionnaire JSON avec `document_type`, `source_name`, `extracted_text`, `extracted_data`, `document_analysis`, `processing_status`, `errors`, `ocr`, `raw_llm_output`, `classification`, `field_evidence`, `unexecuted_components` et `ocr_comparison`. Un type hors liste échoue sans forcer le schéma facture. Un fichier illisible ou vide donne `failed` ou des champs `null`. Aucun texte n’est inventé.

Le backend applicatif n’est pas dans cette racine et n’a pas été modifié. L’exemple d’appel FastAPI déjà présent dans `ai_engine/README.md` n’est pas branché.

## Exemples JSON pointés

Ces fichiers n’ont pas été réécrits aujourd’hui.

- Facture : `tests/ai/real_invoice_after_classifier.json` — `document_type` `invoice`, `supplier` `ACME SA`, `invoice_number` `FAC-001`, `due_date` `null`, `processing_status` `partial`.
- Contrat : `tests/ai/real_generated_contract_after_classifier.json` — `document_type` `contract`, `contract_reference` `CTR-2026-14`.
- Formulaire : `tests/ai/real_generated_form_after_classifier.json` — `document_type` `form`, `form_type` `Leave Request`, `important_information` `null`.
- Administratif : `tests/ai/real_generated_administrative_after_classifier.json` — `document_type` `administrative`, `reference` `ADM-7781`.
- Document vide : `tests/ai/real_empty_document.json` — `processing_status` `failed`, `extracted_text` vide, `document_type` `unknown`, `extracted_data` `{}`.
- Refus : `tests/ai/real_unknown_mention_memo.json` et `tests/ai/real_cdc_not_invoice.json` — `unknown`, `extracted_data` `{}`.

Contrôle live sans OCR, 20/12/2026 : fichier absent avec type par défaut → `failed`, `unknown`, texte vide. Fichier absent avec `invoice` → `failed`, schéma facture, tous les champs `null`. Type `receipt` ou type vide → `failed`, `unknown`. Aucun de ces appels n’a planté.

## Bugs corrigés

Le pipeline renvoyait déjà un JSON `failed`. Deux tests réécrivaient encore une fixture déjà présente. Ils ne recréent plus le PDF si le fichier existe :

- `tests/ai/test_real_empty_and_unknown.py` : `blank_document.pdf` et `mention_only_memo.pdf` restent datés du 07/12/2026.
- `tests/ai/test_schemas_grounding.py` : deux tests légers ajoutés, fichier absent sans texte inventé, facture absente avec champs `null`.

## Tests

Lot léger, sans EasyOCR, sans PaddleOCR, sans Qwen, sans FUNSD 50 :

`pytest` Python 3.11.9, `PYTHONDONTWRITEBYTECODE=1`, temporaires `F:\Temp\pytest-livraison-final-2026-12-20` : **78 passed**, 0 failed, 10,31 s.

Fichiers : `test_metrics.py`, `test_schemas_grounding.py`, `test_empty_invoice_outcome.py`, `test_classification_cues.py`, `test_chunk_merge.py`, `test_paddle_interface.py`, `test_ocr_language.py`, `test_heavy_model_guard.py`, `test_local_weights_not_loaded.py`, `test_document_ai_availability.py`, `test_ollama_model_choice.py`, `test_tesseract_engine.py`, `test_cleaning.py`, `test_preprocessing.py`, `test_max_pages.py`, `test_known_ocr_categories.py`.

Les tests qui chargent EasyOCR ou Qwen, dont `test_blank_pdf_is_empty_ocr_not_a_model_failure`, n’ont pas été relancés. La preuve vide du 07/12 reste la référence.

## Comparaison OCR du 20 décembre 2026

RAM avant PaddleOCR : 4 077 684 Ko, soit **3 982,11 Mo**, au-dessus de 3 500 Mo. Un moteur à la fois. Mêmes six fixtures déjà présentes, mêmes images prétraitées, OCR anglais. FUNSD 50 non utilisé.

Nouveau fichier : `F:\idp-data\results\ocr_compare_2026-12-20.json`, 15 309 octets, 2026-12-20 13:30:47, `executed` true.

Moyennes sur les cinq fixtures non vides, CER et WER après normalisation des espaces :

| Moteur | RAM avant | CER moyen | WER moyen | Temps moyen |
| --- | ---: | ---: | ---: | ---: |
| Tesseract `F:\Tesseract-OCR\tesseract.exe` | 4 469,62 Mo | 0.0024242424242424242 | 0.01818181818181818 | 1.3513333333333335 s |
| EasyOCR anglais | 4 017,69 Mo | 0.04324012392463468 | 0.10321969696969698 | 40.54866666666666 s |
| PaddleOCR, venv `F:\idp-envs\paddle` | 3 982,11 Mo | 0.01588784808999625 | 0.08313422688422688 | 7.279166666666665 s |

La page blanche a rendu un texte vide pour les trois moteurs. La note française a été lue en anglais, comme le défaut du pipeline. Ce n’est pas un corpus public. Le défaut du pipeline reste EasyOCR.

## Classification

Les étiquettes de vérité sont déjà dans `F:\idp-data\results\scores_from_stored_proofs_2026-12-18.json` et dans `tests/ai/run_final_eval_2026_12_18.py`. Les prédictions ont été relues dans les JSON de preuve, sans nouvel appel au classifieur. `unknown` est exclu des catégories officielles.

Quatre documents officiels, quatre prédictions identiques à l’étiquette :

- accuracy **1.0**
- invoice, contract, form, administrative : precision **1.0**, recall **1.0**, F1 **1.0** chacun

Trois refus `unknown` sont restés `unknown`. Ils ne sont pas une catégorie officielle. Ce lot est petit : quatre fixtures générées. Ce n’est pas un banc public. Le JSON du 18 décembre n’a pas été réécrit. L’extraction contrat y garde un écart déjà enregistré sur `important_information` ; aucun nouveau score d’extraction n’a été inventé aujourd’hui.

## LayoutLM, Donut, Qwen, Llama, Mistral

| Technologie | Cette fois | Mesure et raison |
| --- | --- | --- |
| LayoutLM | pas de nouvelle forward | Preuve du 12/12 `executed` true conservée. Tête de classification absente. `inspect_layoutlm` n’a chargé ni `torch` ni `transformers`. |
| Donut | non téléchargé, non inféré | Poids absents. RAM 4 521,34 Mo, sous 5 500 Mo. `inspect_donut` : `executed` false. |
| Qwen `qwen2.5:1.5b` | listé, non inféré depuis F: | RAM 4 520,07 Mo, au-dessus de 4 000 Mo. Le processus `ollama.exe` PID 22176, démarré le 2026-12-20 13:12:03, journalise `OLLAMA_MODELS:C:\\Users\\info\\.ollama\\models`. Une inférence depuis F: n’est pas confirmée. Ollama n’a pas été redémarré. |
| Llama `llama3.2:1b` | non pull, non inféré | RAM 4 513,04 Mo, au-dessus de 4 000 Mo. Tag absent de `ollama list`. Un pull écrirait dans le magasin servi par le processus en cours, journalisé sur C:. Aucun pull. |
| Mistral `mistral:7b` | non pull, non inféré | RAM 4 504,15 Mo, sous 8 000 Mo. Tag absent. |

`OLLAMA_MODELS` utilisateur et processus de cette session : `F:\idp-models\ollama`. Copie F: présente. Le serveur en cours ne journalise pas ce chemin.

## Mesures

F: libre en fin d’exécution : **19 192 885 248 octets**. Réserve de 10 Go tenue. Volume F: `HealthStatus=Warning`, `OperationalStatus=Spot Fix Needed`. Aucun `chkdsk`.

RAM de fin : 4 872 680 Ko, soit **4 758,48 Mo**. Mesure : `Win32_OperatingSystem.FreePhysicalMemory`.

## Limites et blocages

- Qwen n’a pas été inféré depuis F: tant que le serveur en cours sert `C:\Users\info\.ollama\models`.
- Donut reste sans poids, sous 5 500 Mo.
- Llama n’est pas installé ; le pull est bloqué par le magasin C: du serveur en cours.
- Mistral reste sous 8 000 Mo.
- LayoutLM n’a pas de tête de classification ; aucune tête n’a été inventée.
- Les scores de classification portent sur quatre fixtures, pas sur un jeu public.
- F: signale encore un spot fix.
- `logger.exception` écrit encore une trace pour un fichier absent ; l’appelant reçoit quand même un JSON `failed`.

## Dossier de livraison

`F:\Intelligent-Document-Processing\reports\LIVRAISON_AI_DS_20_12_2026.md`

## Centralisation du 20 décembre 2026, après-midi

Carte lue avant copie : `reports\CARTE_STOCKAGE_F_20_12_2026.md`. Les anciens dossiers restent en place. Aucun fichier n’a été supprimé. Les jonctions de `F:\IDP-Workspace` n’ont pas été modifiées. `backend/`, `frontend/` et `automation/` sont absents et n’ont pas été touchés. C: et D: n’ont pas été écrits, sauf lecture de `C:\Users\info\.ollama`.

### Arborescence réelle

```
F:\Intelligent-Document-Processing
  ai_engine\
  datasets\
    forms\funsd\          déjà présent, non écrasé
    funsd\                copie de F:\idp-data\funsd
  environments\           jonction vers F:\idp-envs
  models\
    easyocr\
    paddleocr\
    huggingface\
    ollama\
  reports\
  results\                22 JSON + 2 scripts, copies de F:\idp-data\results
  scripts\
  tests\
  MIGRATION_F.md
```

`cache\` n’a pas été créé : `F:\idp-cache` est vide. `models\layoutlm` et `models\donut` n’ont pas été créés vides. Tesseract reste `F:\Tesseract-OCR`.

### Copies vérifiées par SHA-256

| Fichier | SHA-256 | Identique |
| --- | --- | --- |
| EasyOCR `english_g2.pth` | `E2272681D9D67A04E2DFF396B6E95077BC19001F8F6D3593C307B9852E1C29E8` | oui |
| EasyOCR `craft_mlt_25k.pth` | `4A5EFBFB48B4081100544E75E1E2B57F8DE3D84F213004B14B85FD4B3748DB17` | oui |
| EasyOCR `latin_g2.pth` | `AAA95BE1C4A9CB3496879BED7C520886CE1164F89E026F0C54488394E74E8C55` | oui |
| Paddle `det\en_PP-OCRv3_det_infer\inference.pdmodel` | `C4BFB1B05D9D1D5A760801EAF6D20180EF7E47BCC675FB17D1F3A89DA5FEF427` | oui |
| LayoutLM `pytorch_model.bin` | `5124EE7A886D80FAD60E357CE9F0686D088E157E07321C218252AC706B58F633` | oui |
| Blob Qwen | `183715C435899236895DA3869489CC30AC241476B4971A20285B1A462818A5B4` | oui, aussi égal à C: |
| FUNSD `82092117.png` | `279654591D7DE3745E5EFAF39D3BE413BAAB267BE7170082D1922690566C5AD1` | oui |
| FUNSD `82092117.json` | `4A492DC09486D4AEC7C8ED6CFA780E7779F16572DB0845F4D2F6C52057D236A8` | oui |

Les 22 JSON et les 2 scripts de `F:\idp-data\results` ont le même SHA-256 dans `F:\Intelligent-Document-Processing\results`. Écart : 0.

Après ces empreintes, le code IA et les lanceurs pointent vers `F:\Intelligent-Document-Processing\models\...`. `HF_HOME`, `HUGGINGFACE_HUB_CACHE`, `TRANSFORMERS_CACHE`, `TORCH_HOME` et `EASYOCR_MODEL_DIR` sont posés sur F: par `ai_engine/document_ai/common.py`. Les preuves historiques sous `F:\idp-data\results` n’ont pas été réécrites. La comparaison OCR du 20/12 n’a pas été refaite : `ocr_compare_2026-12-20.json` reste 15 309 octets, 13:30:47.

### Ollama réellement utilisé

`ollama.exe` PID 8336, démarré 2026-12-20 13:55:56, écoute encore. `ollama list` : `qwen2.5:1.5b`. Variable utilisateur `OLLAMA_MODELS=F:\Intelligent-Document-Processing\models\ollama`.

Preuve fichier, pas seulement la variable : `ollama list` à 14:18:22 a mis à jour le LastAccess du manifeste `F:\Intelligent-Document-Processing\models\ollama\manifests\registry.ollama.ai\library\qwen2.5\1.5b`. Le manifeste `C:\Users\info\.ollama\models\manifests\registry.ollama.ai\library\qwen2.5\1.5b` est resté à 13:55:04. Le journal de l’application tray `C:\Users\info\AppData\Local\Ollama\server.log` montre encore `OLLAMA_MODELS:C:\\Users\\info\\.ollama\\models` pour le démarrage de 13:54:57, puis des échecs de bind. Le processus 8336 n’écrit pas dans ce journal. Le probe du port 11435, `F:\Temp\ollama_project_models_probe_2026-12-20.err.log`, journalise `OLLAMA_MODELS:F:\\Intelligent-Document-Processing\\models\\ollama`.

Qwen a été inféré depuis ce stockage : `results\qwen_from_f_2026-12-20.json`, `executed` true, 9,609 s, facture ACME SA / FAC-001. `C:\Users\info\.ollama` n’a pas été supprimé. Aucun pull Llama ou Mistral.

### Tests, RAM, disque

Lot léger après changement de chemins : **78 passed**, 0 failed, 9,41 s. Temporaires `F:\Temp\pytest-centralisation-2026-12-20`.

RAM de fin : 4 216 316 Ko, soit **4 117,50 Mo**. F: libre : **17 562 263 552 octets**. Réserve de 10 Go tenue.

| Technologie | Cette fois | Mesure et raison |
| --- | --- | --- |
| Qwen `qwen2.5:1.5b` | inféré | JSON nouveau, stockage projet. RAM alors au-dessus de 4 000 Mo. |
| Donut | non chargé | Poids absents. RAM de fin 4 117,50 Mo, sous 5 500 Mo. Pas de téléchargement. |
| Llama `llama3.2:1b` | non chargé | Tag absent de `ollama list`. Pas de pull dans l’étape Ollama. |
| Mistral `mistral:7b` | non chargé | RAM 4 117,50 Mo, sous 8 000 Mo. Tag absent. Pas de pull. |
| LayoutLM | pas de nouvelle forward | Preuve du 12/12 conservée, 1 332 octets, 19:38:32. |

### Matrice CDC courte

| Exigence | Preuve | État |
| --- | --- | --- |
| OCR EasyOCR par défaut | `ai_engine/config.py` → `models\easyocr` | poids copiés, SHA-256 identique |
| PaddleOCR optionnel | `paddle_ocr_engine.py` → `models\paddleocr` | pdmodel SHA-256 identique |
| Tesseract hors projet | `F:\Tesseract-OCR\tesseract.exe` | non copié, 117 Mo évités |
| LayoutLM local | `pytorch_model.bin` sous `models\huggingface` | copie vérifiée, pas de nouvelle forward |
| Donut | dossier poids absent | non exécuté |
| Qwen local | `qwen_from_f_2026-12-20.json`, `ollama list` | exécuté depuis `models\ollama` |
| Llama / Mistral | `ollama list` sans ces tags | non exécutés |
| Quatre catégories, `unknown`, champs `null` | tests légers 78 passed | inchangé |
| FUNSD conservé | `datasets\forms\funsd` et copie `datasets\funsd` | originaux `F:\idp-data` intacts |
| Venvs non cassés | jonction `environments` → `F:\idp-envs` | `pyvenv.cfg` non déplacé |
| Anciens chemins encore lisibles | `F:\idp-models`, `F:\idp-data`, `F:\idp-envs` présents | centralisation progressive, anciens dossiers non remplacés |

### Non déplacé, et pourquoi

- `F:\idp-envs` : `pyvenv.cfg` contient des chemins absolus. Jonction seulement.
- `F:\idp-models` : copie vérifiée, originaux laissés. Pas de jonction à la place d’un dossier plein.
- `F:\idp-data` : FUNSD et preuves copiés, originaux laissés.
- `F:\idp-cache` : vide. Aucun sous-cache vide créé.
- `F:\Tesseract-OCR` : binaire déjà sur F:, copie inutile.
- `F:\IDP-Workspace` : jonctions existantes non touchées. `models` pointe encore vers `F:\idp-models`.
- `C:\Users\info\.ollama` : conservé.
- `F:\idp-installers`, `F:\idp-backup`, `F:\IDP-backup-2026-12-18`, `F:\pip-cache`, `F:\Temp` : hors cible de copie.

Les anciens chemins n’ont pas été cassés. La centralisation n’est pas déclarée terminée au sens d’un déplacement unique : les copies projet sont en service, les originaux restent.
