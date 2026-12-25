# Inventaire de sécurisation IDP — 23 décembre 2026

Projet de travail : `C:\Users\info\Intelligent-Document-Processing`  
Originaux lus uniquement : `F:\Intelligent-Document-Processing`  
Sauvegardes lues uniquement : `F:\IDP-backup-2026-12-18`, `F:\idp-backup`, `F:\IDP-Workspace`  
Aucune écriture sur F:. F: n'est pas réparé.

## Disques au moment de l'inventaire

| Volume | Libre mesuré | Note |
| --- | --- | --- |
| C: | 0,227 Go au début ; ~0,157 Go avant rédaction de cet inventaire | Espace insuffisant pour copier les datasets FUNSD |
| F: | 13,10 Go | NTFS, `HealthStatus=Warning`, `OperationalStatus=Full Repair Needed`, `fsutil dirty query` = volume non intègre |
| Disque 1 Realtek RTL9210B-CG | — | `IsReadOnly=True` |

`F:\PostgreSQL\data` n'a pas été démarré, ni réinitialisé, ni modifié.

## Comparaison C: / F:

Filtres : hors `node_modules`, `__pycache__`, `.git`, `.pytest_cache`, `backend\storage`.

### frontend

- C: présent, 40 fichiers sources.
- F: `frontend` absent.
- Rien à copier depuis F:. Original React conservé sur C:.

### backend

- Aucun fichier F: manquant sur C:.
- Aucun fichier F: plus récent.
- 11 fichiers C: plus récents, conservés : `.env`, `.env.example`, `app\api\documents.py`, `app\config.py`, `app\models.py`, `app\schemas.py`, `app\security\files.py`, `app\services\documents.py`, `README.md`, `tests\conftest.py`, `tests\test_api_documents.py`.
- 3 fichiers uniquement sur C: : `alembic\versions\20261223_0002_field_corrections.py`, `app\services\corrections.py`, `tests\test_field_corrections.py`.
- Hash `app\services\documents.py` : C `772607531DB42F572195D9525B8CCFFA7BB917BA9E3291753F490BB6033A111F` ; F `018F9B6AA9007605640912E346E93F890B3FFFC4AECCC26A208A9FFD32E060B1`.

### ai_engine

Avant copie, C: était en retard sur F: (copie du 7-10 décembre contre F: du 16-20 décembre).

Fichiers manquants sur C:, copiés ensuite :
- `document_ai\donut_generate_cli.py` 3976 o, SHA256 `F401F6F135D4BC630A8613EDE9A623B343C69361C79C02EAF79C383C8CAF8B71`
- `extraction\keywords.py` 2668 o, SHA256 `058D6D932052BFD8331AF8B54939A1EFC0883677EAFE5A5D8D3F97041627A179`

F: plus récent, copié vers C: après comparaison date/taille/hash :
- `pipeline.py`, `config.py`, `cleaning\validation_service.py`, `datasets\funsd.py`
- `document_ai\common.py`, `document_ai_service.py`, `donut_engine.py`, `layoutlm_engine.py`
- `llm\ollama_client.py`, `llm\prompts.py`
- `ocr\easyocr_engine.py`, `paddle_ocr_engine.py`, `tesseract_engine.py`

Hash `pipeline.py` avant copie : C `2440D90320F2523FE4337C9A9B03D2DD8E011D76270F907871697BCFDFD0FE49` ; F `F10AB6615C30E9D6366FE0D699C7D6F8D4533001123694F2CD569FAD19760995`.  
Après copie, C: = F: pour `ai_engine` (0 manquant, 0 F: plus récent).

Le backend live lit toujours `AI_PROJECT_ROOT=F:\Intelligent-Document-Processing`.

### datasets

- 406 fichiers identiques des deux côtés.
- 399 fichiers présents sur F: et absents sur C:, 44 601 689 octets.
- Détail : `funsd\dataset.zip` ; 149 annotations + 149 images d'entraînement ; 50 annotations + 50 images de test.
- **Non copiés** : C: n'avait qu'environ 0,23 Go libres. Copier 44,6 Mo aurait encore réduit la marge déjà critique.

### tests

Avant copie : 6 fichiers F: manquants sur C:, 13 fichiers F: plus récents.  
Copiés vers C: après comparaison. Après copie : 0 manquant, 0 F: plus récent.

Manquants copiés : `run_final_eval_2026_12_18.py`, `test_local_weights_not_loaded.py`, `test_model_paths_and_mistral_absent.py`, `test_pipeline_robustness.py`, `test_yake_four_categories.py`, `test_yake_keywords.py`.

### reports

Avant copie : 20 rapports F: absents de C:, 1 rapport F: plus récent (`CHECKLIST_AI_DS_10_12_2026.md`).  
Copiés vers C:. Les rapports C: du 23 décembre (`RAPPORT_FINALISATION_2026-12-23.md`, `RAPPORT_REPRISE_2026-12-23.md`) ont été conservés.  
Après copie : 0 manquant, 0 F: plus récent.

## Copie réellement effectuée

- Mesure avant copie : 239 460 352 octets libres sur C:.
- 55 fichiers copiés de F: vers C:, 292 680 octets.
- Hash SHA256 vérifié après chaque copie.
- Aucun fichier C: plus récent n'a été écrasé.
- Datasets FUNSD non copiés.
- F: non modifié (`LastWriteTime` racine projet : 20/12/2026 16:11:48).

## Sauvegardes lues

### `F:\IDP-backup-2026-12-18`

- 579 fichiers, 83 `.py`, 30 344 431 octets.
- Contient `ai_engine`, `datasets`, `reports`, `scripts`, `tests`, `MIGRATION_F.md`.
- **Pas de `backend`, pas de `frontend`.**
- `ai_engine\pipeline.py` de cette sauvegarde : 12/12/2026, hash `4B1E4AFF9A8F3016F0CD320E5F32CFF51FF5000D503CAEF83138544CF2859E69`, plus ancien que F: live du 20/12/2026.

### `F:\idp-backup\ai-before-funsd`

- 67 fichiers, 374 021 octets.
- Contient `ai_engine` et `tests` antérieurs à FUNSD.

### `F:\IDP-Workspace`

Jonctions lisibles, cibles présentes :

| Lien | Cible |
| --- | --- |
| `project` | `F:\Intelligent-Document-Processing` |
| `models` | `F:\idp-models` |
| `data` | `F:\idp-data` |
| `envs` | `F:\idp-envs` |
| `cache` | `F:\idp-cache` |
| `installers` | `F:\idp-installers` |
| `backup` | `F:\idp-backup` |

## Fichiers importants hors copie C:

| Chemin | Taille lue |
| --- | --- |
| `F:\Intelligent-Document-Processing\models` | 68 fichiers, 3547,52 Mo |
| `F:\idp-models` | 35 fichiers, 1510,86 Mo |
| `F:\idp-envs` | 26430 fichiers, 1031,58 Mo |
| `F:\PostgreSQL\data` | 2518 fichiers, 331,58 Mo |
| `C:\Users\info\Intelligent-Document-Processing\var\pgdata` | copie de travail, ~332 Mo |
| EasyOCR `craft_mlt_25k.pth` | présent sur F: |
| Ollama | uniquement `qwen2.5:1.5b` |

## Ce qui n'a pas été fait

- Aucune réparation F:, aucun CHKDSK, aucun formatage.
- Aucune copie des 44,6 Mo FUNSD vers C:.
- Aucune écriture sur F:.
- MongoDB non ajouté : `mongod.exe` absent.
- n8n / Celery / Redis non démarrés : ports 5678, 6379, 5555 fermés.
