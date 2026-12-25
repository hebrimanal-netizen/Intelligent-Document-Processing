# Rapport final Backend IDP — 20 décembre 2026

Racine Backend : `F:\Intelligent-Document-Processing\backend`.
Pipeline IA réutilisé : `F:\Intelligent-Document-Processing\ai_engine`.
Frontend inchangé : `C:\Users\info\Intelligent-Document-Processing\frontend`.

## Ce qui fonctionne

- API FastAPI exécutable sur `http://127.0.0.1:8000`.
- Swagger : `http://127.0.0.1:8000/docs`.
- OpenAPI : `http://127.0.0.1:8000/openapi.json`.
- PostgreSQL `idp` : tables `documents`, `processing_results`, `extracted_fields`, `processing_logs`.
- Alembic : révision `20261220_0001`.
- Upload PDF, PNG, JPG avec contrôle d'extension, taille, signature et nom de fichier.
- Stockage local des originaux, métadonnées en base.
- Appel réel de `process_document` : EasyOCR, Qwen `qwen2.5:1.5b` via Ollama, YAKE.
- Persistance du texte OCR, catégorie, mots-clés, champs extraits, champs manquants, erreurs, statuts et dates.
- `unknown` traité comme refus / classification non concluante.
- Aucune validation automatique.
- Revue humaine `validated` / `rejected` / `pending_review`.
- Dashboard calculé depuis PostgreSQL.
- CORS pour `http://127.0.0.1:5173`.
- `/api/health` : database ok, ollama ok, pipeline ok, storage ok.

## Intégration réelle observée

Document live `sample_invoice.pdf` :

- `document_type` : `invoice`
- `processing_status` : `partial` (LayoutLM et Donut non exécutés, comportement du pipeline)
- `workflow_status` : `pending_review` parce que `due_date` est `null`
- OCR EasyOCR, 8 lignes
- Extraction : supplier `ACME SA`, invoice_number `FAC-001`, invoice_date `2026-12-05`, totaux 10000 / 2000 / 12000, currency `EUR`, due_date `null`
- YAKE exécuté, mots-clés ancrés dans le texte OCR
- Document non validé automatiquement

## Tests

### Synthétiques / API / PostgreSQL

Commande : `pytest tests/test_file_security.py tests/test_workflow.py tests/test_api_documents.py`

Résultat : **15 passed**, 0 failed, 4,24 s.

Couverture : signatures de fichiers, extensions refusées, upload PDF/PNG/JPG sans IA, documents invalides, suppression sans confirmation, statuts, dashboard, Swagger.

### Pipeline réel

Commande : `pytest tests/test_real_pipeline.py -s`

Résultat : **4 passed**, 0 failed, 331,29 s.

- PDF facture réel : EasyOCR + Qwen + YAKE
- PNG facture réel
- PDF vide : `failed`, aucun champ inventé
- Revue humaine après traitement réel

Ces tests n'utilisent aucun mock du pipeline.

## Choix techniques

- JWT non activé : le frontend n'envoie pas d'authentification.
- Celery / Redis non ajoutés : Redis n'est pas installé, RAM limitée. `wait=false` utilise les tâches d'arrière-plan FastAPI.
- Un seul traitement IA à la fois, verrou de processus, pour respecter la RAM.
- Fichiers hors PostgreSQL, dans `backend\storage\originals`.

## Ce qui reste à faire

- Relier visuellement le frontend déjà en cours : il découvre les endpoints via OpenAPI. Les liens de téléchargement du frontend n'utilisent pas encore `requestUrl()`, donc en mode Vite ils peuvent viser le port 5173 au lieu de 8000. Le frontend n'a pas été modifié.
- L'authentification pourra être ajoutée plus tard si le frontend l'exige.
- Redis / Celery seulement si Redis est installé et si la RAM le permet.
- LayoutLM, Donut, PaddleOCR et Tesseract restent hors du chemin par défaut du pipeline, comme avant.
- `processing_status=partial` restera fréquent tant que LayoutLM et Donut ne tournent pas dans `process_document`.

## Lancement

Voir `backend\README.md`.
Swagger : http://127.0.0.1:8000/docs
