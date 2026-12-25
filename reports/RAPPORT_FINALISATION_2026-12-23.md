# Rapport de finalisation IDP — 23 décembre 2026

Projet ouvert : `C:\Users\info\Intelligent-Document-Processing`
Backend / IA d'origine : `F:\Intelligent-Document-Processing`

## Architecture réelle

- Frontend React : `C:\Users\info\Intelligent-Document-Processing\frontend` (8 pages).
- `F:\Intelligent-Document-Processing\frontend` n'existait pas.
- Backend d'origine : `F:\Intelligent-Document-Processing\backend`.
- IA : `F:\Intelligent-Document-Processing\ai_engine`, `process_document`.
- Aucune deuxième architecture IA n'a été créée. Le backend de travail est une copie C: du backend F:, rendue nécessaire par le refus d'écriture.

## Blocages d'écriture F:

| Chemin | Message exact |
| --- | --- |
| `F:\Intelligent-Document-Processing\_write_probe_idp_20261223.txt` | `Média protégé en écriture.` |
| `F:\Intelligent-Document-Processing\backend\_write_probe_idp_20261223.txt` | `Média protégé en écriture.` |
| `F:\idp-cache\_write_probe_idp_20261223.txt` | `Média protégé en écriture.` |
| `F:\PostgreSQL\data\_write_probe_idp_20261223.txt` | `Média protégé en écriture.` |
| `C:\Users\info\Intelligent-Document-Processing\frontend\node_modules\_write_probe.txt` (jonction vers F:) | `Média protégé en écriture.` |

La copie du frontend vers F: a échoué. L'original C: a été conservé.

## PostgreSQL

- Service `postgresql-x64-18` : `Stopped`. `Start-Service` a échoué : `Impossible d'ouvrir le service postgresql-x64-18`.
- `C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe` : code `-1073741515` (DLL introuvable). `postgres.exe` y est absent.
- `F:\PostgreSQL\bin\pg_ctl.exe start -D F:\PostgreSQL\data` : `FATAL: n'a pas pu supprimer le vieux fichier verrou « postmaster.pid » : Permission denied`.
- Copie de travail : `C:\Users\info\Intelligent-Document-Processing\var\pgdata` (331,58 Mo, 2518 fichiers). Original F: non modifié, non réinitialisé.
- Démarrage copie : `serveur démarré`, port 5432.
- Bases `idp` et `idp_test` présentes. Alembic `20261220_0001` puis `20261223_0002`.
- Table ajoutée : `field_corrections`.
- Incident : premier `PATCH /fields` a provoqué `client backend ... arrêté par l'exception 0xC0000005` pendant `UPDATE processing_results SET missing_fields`. PostgreSQL a récupéré tout seul. Le second essai a persisté la correction.

## Commandes réellement lancées

```text
pg_ctl start -D C:\Users\info\Intelligent-Document-Processing\var\pgdata
alembic upgrade head
pytest tests/test_file_security.py tests/test_workflow.py tests/test_api_documents.py tests/test_field_corrections.py
npm run build
python run.py
POST /api/documents/upload auto_process=false
POST /api/documents/8913168e-84f3-44a1-882b-8ff4c762397d/process?wait=true
PATCH /api/documents/.../fields
PATCH /api/documents/.../status
```

## Résultats de tests

### Backend synthétique
`18 passed` (relancé après les corrections live).

### Frontend
`tsc --noEmit && vite build` : succès, 413 modules.

### Pipeline réel
Document `8913168e-84f3-44a1-882b-8ff4c762397d`, `sample_invoice.pdf` :
- HTTP 200, 90,76 s
- EasyOCR, 8 lignes, bbox présentes
- `document_type=invoice`, Qwen `qwen2.5:1.5b`
- `processing_status=partial` (LayoutLM/Donut non exécutés, RAM insuffisante pour Donut)
- `due_date=null` avant correction
- workflow `pending_review`, jamais validé automatiquement

### Correction + relecture
- `due_date` corrigé en `2026-12-20`
- `extracted_data_original.due_date` reste `null`
- ligne `field_corrections` : `due_date | null | "2026-12-20"`
- validation humaine ensuite : `workflow_status=validated`
- upload `.json` : HTTP 415

### Navigateur
Pages vérifiées sur `http://127.0.0.1:5174` : Dashboard, Import, Documents, fiche, Résultats IA, Analytics, Paramètres. Correction, preuves OCR, bbox, `unknown_refusals` et composants non exécutés visibles.

## Automatisation
Workflow FastAPI existant réutilisé : upload, process, persistance, `pending_review`, revue. n8n et Celery non installés / Redis absent. Aucun workflow n8n/Celery n'a tourné.

## MongoDB
CDC : PostgreSQL et MongoDB cités, répartition non fixée. `C:\Program Files\MongoDB\Server\8.2` contient `data` et `log`, pas `mongod.exe`. Port 27017 fermé. MongoDB non ajouté.

## Tableau

| Fonctionnalité | État | Fichiers modifiés | Tests réalisés |
| --- | --- | --- | --- |
| Migration frontend | BLOQUÉ | aucun sur F: | écriture F: refusée, original C: conservé |
| React | TERMINÉ ET TESTÉ | pages, normalize, ExtractionPanel, OcrPreview, CSS, vite.config | `npm run build`, navigation 8 pages |
| Correction humaine | TERMINÉ ET TESTÉ | backend fields/corrections, UI ExtractionPanel | PATCH live + pytest + relecture navigateur |
| PostgreSQL | TERMINÉ ET TESTÉ | migration 0002, copie C: | alembic, psql, persistance correction |
| FastAPI | TERMINÉ ET TESTÉ | routes fields/corrections, CORS 5174 | health, swagger, upload, 415 |
| Intégration IA | TERMINÉ ET TESTÉ | aucun changement pipeline | process réel 90,76 s EasyOCR+Qwen |
| Automatisation | PARTIELLEMENT TERMINÉ | README | workflow FastAPI observé ; n8n/Celery non exécutés |
| MongoDB / CDC | BLOQUÉ | aucun | mongod.exe absent |
| Tests complets | PARTIELLEMENT TERMINÉ | tests correction | 18 pytest synthétiques ; pas de pytest `test_real_pipeline.py` relancé ; pipeline live oui |
| Démonstration | TERMINÉ ET TESTÉ | README, .env.example, ce rapport | parcours navigateur + API |
