# Carte de stockage F: — 20 décembre 2026

Lecture seule avant toute copie. Racine du projet : `F:\Intelligent-Document-Processing`. Jonction `F:\IDP-Workspace\project` → `F:\Intelligent-Document-Processing`, non modifiée. `backend/`, `frontend/` et `automation/` sont absents de cette racine et de `C:\Users\info\Intelligent-Document-Processing`. Aucun `.env` trouvé dans le projet. Mesure F: libre au moment de la carte : **19 192 868 864 octets**. Volume F: `HealthStatus=Warning`, `OperationalStatus=Spot Fix Needed`.

## Dossiers inspectés

| Chemin | Existe | Octets | Fichiers | Rôle |
| --- | --- | ---: | ---: | --- |
| `F:\Intelligent-Document-Processing` | oui | 30 615 061 | 627 | Code IA, tests, rapports, `datasets/` déjà présent. Pas `models/`, `environments/`, `cache/`, `results/`. |
| `F:\idp-models` | oui | 1 584 251 902 | 35 | Poids EasyOCR, PaddleOCR, LayoutLM, copie Ollama Qwen. |
| `F:\idp-data` | oui | 44 661 054 | 422 | FUNSD (`funsd`, 44 601 689 octets, 399 fichiers) et preuves JSON (`results`, 59 365 octets, 23 fichiers). |
| `F:\idp-envs` | oui | 973 826 590 | 21 729 | Venvs `dl` et `paddle`. `pyvenv.cfg` contient des chemins absolus. Ne pas déplacer. |
| `F:\idp-cache` | oui | 0 | 0 | Cache prévu, vide. |
| `F:\idp-installers` | oui | 26 573 224 | 1 | Installeur `tesseract-ocr-w64-setup-5.5.3.20260724.exe`. |
| `F:\idp-backup` | oui | 374 021 | 67 | Sauvegarde `ai-before-funsd`. |
| `F:\IDP-Workspace` | oui | 2 906 | 1 | Organisation par jonctions. Ne pas casser. |
| `F:\IDP-backup-2026-12-18` | oui | 30 344 449 | 580 | Copie du code du 18 décembre. |
| `F:\Tesseract-OCR` | oui | 117 507 324 | 134 | Binaire Tesseract. `tesseract.exe` 1 867 784 octets. Ne pas déplacer. |
| `F:\pip-cache` | oui | 389 877 561 | 527 | Cache pip déjà sur F:. |
| `F:\Temp` | oui | 1 869 697 | 64 | Temporaires de travail. |

## Contenu utile de `F:\idp-models`

| Sous-dossier | Octets | Fichiers | Poids principal |
| --- | ---: | ---: | --- |
| `easyocr` | 127 987 404 | 4 | `english_g2.pth` 15 143 997, `craft_mlt_25k.pth` 83 152 330, `latin_g2.pth` 15 406 141 |
| `paddleocr` | 16 404 627 | 9 | `det\en_PP-OCRv3_det_infer\inference.pdmodel` 1 590 133 |
| `huggingface` | 453 792 980 | 15 | `microsoft-layoutlm-base-uncased\pytorch_model.bin` 453 093 832. Donut absent. |
| `ollama` | 986 066 891 | 7 | blob Qwen `sha256-183715c435899236895da3869489cc30ac241476b4971a20285b1a462818a5b4` 986 048 512 |

## Jonctions `F:\IDP-Workspace`

| Lien | Cible |
| --- | --- |
| `project` | `F:\Intelligent-Document-Processing` |
| `models` | `F:\idp-models` |
| `data` | `F:\idp-data` |
| `envs` | `F:\idp-envs` |
| `cache` | `F:\idp-cache` |
| `installers` | `F:\idp-installers` |
| `backup` | `F:\idp-backup` |

## `pyvenv.cfg`

- `F:\idp-envs\dl\pyvenv.cfg` : `command = ... F:\idp-envs\dl`, Python 3.11.9, `home = C:\Users\info\AppData\Local\Programs\Python\Python311`.
- `F:\idp-envs\paddle\pyvenv.cfg` : `command = ... F:\idp-envs\paddle`, Python 3.11.9.

## Chemins absolus dans le code IA et les scripts

Le code pointe encore vers les anciens dossiers F:, pas vers `F:\Intelligent-Document-Processing\models`.

- EasyOCR : `ai_engine/config.py` défaut `F:\idp-models\easyocr`. Tests `tests/ai/test_latin_sample_ocr.py`.
- PaddleOCR : `ai_engine/ocr/paddle_ocr_engine.py` → `F:\idp-models\paddleocr\...`.
- LayoutLM : `ai_engine/document_ai/layoutlm_engine.py` → `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased` et `F:\idp-models\layoutlm`.
- Donut : `ai_engine/document_ai/donut_engine.py` → `F:\idp-models\huggingface\naver-clova-ix-donut-base` et `F:\idp-models\donut`.
- Hugging Face : `ai_engine/document_ai/common.py` pose `HF_HOME`, `HUGGINGFACE_HUB_CACHE`, `TRANSFORMERS_CACHE` sur `F:\idp-models\huggingface`.
- Tesseract : `ai_engine/ocr/tesseract_engine.py` → `F:\Tesseract-OCR\tesseract.exe`.
- FUNSD : `ai_engine/datasets/funsd.py` lit d’abord `datasets/forms/funsd`, puis `F:\idp-data\funsd\dataset`.
- Preuves : scripts et lanceurs écrivent sous `F:\idp-data\results`.
- Venvs : lanceurs LayoutLM/Donut appellent `F:\idp-envs\dl\Scripts\python.exe`.
- Cache pip / temp des scripts : `F:\pip-cache`, `F:\Temp`.
- Ollama : lanceurs Llama/Mistral exigent `OLLAMA_MODELS=F:\idp-models\ollama`. Variable utilisateur actuelle : `F:\idp-models\ollama`. Journal du serveur en cours : `OLLAMA_MODELS:C:\\Users\\info\\.ollama\\models`.

## Datasets déjà dans le projet

`F:\Intelligent-Document-Processing\datasets` existe : 406 fichiers, 27 774 600 octets, dont `forms\funsd`. `datasets\funsd` n’existe pas. `F:\idp-data\funsd` reste la copie d’archive, 399 fichiers, 44 601 689 octets.

## Cible demandée, état avant copie

La cible place `models/`, `environments/`, `cache/`, `results/` sous `F:\Intelligent-Document-Processing`. Aucun de ces quatre noms n’existe encore dans le projet. `datasets/` existe déjà et ne doit pas être écrasé.
