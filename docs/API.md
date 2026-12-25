# Documentation API

Base : `http://127.0.0.1:8000`

Swagger : `http://127.0.0.1:8000/docs`

Toutes les routes documents, modèles, tâches et workflows exigent une session. `GET /api/health` est public.

## Santé

- `GET /api/health` — base, stockage, Ollama, pipeline, `details.model_status`

## Authentification

- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/logout`
- `GET /api/auth/users` (admin)
- `POST /api/auth/users` (admin)
- `DELETE /api/auth/users/{user_id}` (admin)

## Documents

- `POST /api/documents/upload` — PDF, JPG, JPEG, PNG
- `GET /api/documents`
- `GET /api/documents/{id}`
- `POST /api/documents/{id}/process` — corps JSON : `wait`, `document_type`, `ocr_engine` (`easyocr` par défaut, `tesseract`, `paddleocr`)
- `POST /api/documents/{id}/reprocess`
- `PATCH /api/documents/{id}/status` — `validated`, `rejected`, `pending_review`
- `PATCH /api/documents/{id}/fields`
- `GET /api/documents/{id}/file`
- `GET /api/documents/{id}/download`

Si PaddleOCR ou Tesseract ne produit aucun texte, le pipeline reprend EasyOCR et conserve l'erreur d'origine.

## Modèles optionnels

- `GET /api/models/status`
- `POST /api/models/layoutlmv3/{id}` — encodeur gelé + tête logistique. Ne remplace pas TF-IDF.
- `POST /api/models/donut/{id}` — file Celery `idp.donut_infer` si un worker est présent, sinon exécution directe. Retourne `task_id` si la tâche est en file.

LayoutLMv3 et Donut ne sont pas chargés ensemble. Donut refuse de démarrer sous 5500 Mo libres.

## Tâches

- `GET /api/tasks/status`
- `GET /api/tasks/{task_id}`

## Tableau de bord et workflows

- `GET /api/dashboard/stats`
- `GET /api/workflows/summary`
- `GET /api/notifications`
- `POST /api/workflows/run-processed`
- `GET /api/documents/{id}/workflow`
- `POST /api/documents/{id}/workflow`
