# Frontend IDP

Interface React cinématique du projet Intelligent Document Processing.

## Intégration

Le frontend découvre le backend via `GET /openapi.json` sur `VITE_API_BASE_URL` (défaut `http://127.0.0.1:8000`). Il n'appelle que les endpoints réellement déclarés et n'invente aucun résultat d'OCR, de classification ou d'extraction.

Endpoints utilisés lorsqu'ils existent :

- `GET /api/health`
- `POST /api/documents/upload`
- `POST /api/documents/{document_id}/process`
- `GET /api/documents`
- `GET /api/documents/{document_id}`
- `GET /api/documents/{document_id}/result`
- `PATCH /api/documents/{document_id}/status`
- `PATCH /api/documents/{document_id}/fields`
- `GET /api/documents/{document_id}/corrections`
- `GET /api/documents/{document_id}/download|file|original`
- `GET /api/dashboard/stats`

`unknown` est affiché comme un refus de classification, pas comme une cinquième catégorie.

## Lancer

```powershell
cd C:\Users\info\Intelligent-Document-Processing\frontend
$env:npm_config_cache = "D:\IDP-Backup\tmp\npm-cache"
npm run dev
```

Puis ouvrir `http://127.0.0.1:5173` (ou `5174` si 5173 est déjà pris).

Le cache Vite et le build restent dans `C:\Users\info\Intelligent-Document-Processing\.idp-cache` via `vite.config.ts`. F: n'est pas utilisé en écriture.

`node_modules` est une jonction vers `C:\idp-cache\idp-frontend-app\node_modules`, copie locale de l'ancien cache F:.
