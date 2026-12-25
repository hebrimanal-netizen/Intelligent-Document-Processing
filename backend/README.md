# Backend IDP

Backend FastAPI du projet Intelligent Document Processing.

Il réutilise le pipeline IA de la copie de travail `C:\Users\info\Intelligent-Document-Processing\ai_engine`. Les poids EasyOCR restent lus depuis `F:\Intelligent-Document-Processing\models\easyocr`. Les résultats OCR, classification, extraction et YAKE ne sont jamais simulés. Le pipeline tourne dans un processus enfant pour qu'un crash OCR n'arrête pas FastAPI.

## Emplacement réel au 23 décembre 2026

- Projet ouvert / frontend : `C:\Users\info\Intelligent-Document-Processing`
- Backend de travail : `C:\Users\info\Intelligent-Document-Processing\backend` (copie de `F:\Intelligent-Document-Processing\backend`, car F: a refusé l'écriture)
- Pipeline IA de travail : `C:\Users\info\Intelligent-Document-Processing\ai_engine`
- Poids EasyOCR lus seulement : `F:\Intelligent-Document-Processing\models\easyocr`
- Environnement Python : `F:\idp-envs\backend`
- PostgreSQL de travail : copie `C:\Users\info\Intelligent-Document-Processing\var\pgdata` (l'original `F:\PostgreSQL\data` n'a pas été réinitialisé)
- Originaux : `C:\Users\info\Intelligent-Document-Processing\backend\storage\originals`

## Lancer

```powershell
# PostgreSQL de travail (copie C:, pas un reset)
& "F:\PostgreSQL\bin\pg_ctl.exe" start -D "C:\Users\info\Intelligent-Document-Processing\var\pgdata" -l "C:\Users\info\Intelligent-Document-Processing\var\pg_start.log"

cd C:\Users\info\Intelligent-Document-Processing\backend
$env:TEMP = "D:\IDP-Backup\tmp"
$env:TMP = "D:\IDP-Backup\tmp"
$env:IDP_TEMP_DIR = "D:\IDP-Backup\tmp"
$env:EASYOCR_MODEL_DIR = "F:\Intelligent-Document-Processing\models\easyocr"
$env:HF_HOME = "F:\Intelligent-Document-Processing\models\huggingface"
$env:OLLAMA_MODELS = "F:\Intelligent-Document-Processing\models\ollama"
F:\idp-envs\backend\Scripts\python.exe run.py
```

- API : http://127.0.0.1:8000
- Swagger : http://127.0.0.1:8000/docs

## Endpoints

| Méthode | Chemin | Rôle |
| --- | --- | --- |
| GET | `/api/health` | Santé |
| POST | `/api/documents/upload` | Upload |
| GET | `/api/documents` | Liste |
| GET | `/api/documents/{id}` | Détail |
| POST | `/api/documents/{id}/process` | Pipeline réel |
| GET | `/api/documents/{id}/result` | Résultat |
| PATCH | `/api/documents/{id}/status` | Décision humaine |
| PATCH | `/api/documents/{id}/fields` | Correction humaine des champs |
| GET | `/api/documents/{id}/corrections` | Historique des corrections |
| GET | `/api/documents/{id}/download` | JSON pipeline |
| GET | `/api/documents/{id}/file` | Fichier original |
| GET | `/api/documents/{id}/original` | Prévisualisation |
| DELETE | `/api/documents/{id}?confirm=true` | Suppression contrôlée |
| GET | `/api/dashboard/stats` | Statistiques |

La valeur initiale d'extraction reste dans `extracted_data_original` et dans le JSON pipeline. La valeur corrigée est persistée dans `field_corrections`.

## Tests

```powershell
cd C:\Users\info\Intelligent-Document-Processing\backend
F:\idp-envs\backend\Scripts\python.exe -m pytest tests/test_file_security.py tests/test_workflow.py tests/test_api_documents.py tests/test_field_corrections.py
```
