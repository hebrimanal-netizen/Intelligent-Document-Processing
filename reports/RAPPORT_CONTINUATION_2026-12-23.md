# Rapport de continuation IDP — 23 décembre 2026, fin d'après-midi

Projet : `C:\Users\info\Intelligent-Document-Processing`  
F: lu seulement. F: n'est pas réparé. Inventaire : `reports\INVENTAIRE_SECURISATION_2026-12-23.md`.

## Fichiers comparés / sécurisés

Comparaison C:/F: de `frontend`, `backend`, `ai_engine`, `datasets`, `tests`, `reports`.  
55 petits fichiers F: plus récents ou manquants copiés vers C: (292 680 octets), hash vérifié.  
Backend C: plus récent conservé. Datasets FUNSD manquants non copiés faute d'espace C:.

## Fonctionnalités vérifiées

| Élément | Résultat réel |
| --- | --- |
| FastAPI | `GET /api/health` = ok ; Swagger `/docs` = 200 ; proxy React `/api-proxy/api/health` = 200 après redémarrage |
| React | Dashboard, Documents, fiche facture corrigée, refus `unknown` sur `82092117.png` |
| PostgreSQL copie `var\pgdata` | `pg_isready` accepte ; 6 documents ; 3 corrections `due_date` |
| Correction humaine | Relecture API : original `due_date=null`, corrigé `2026-12-20` |
| Pipeline persisté | Document `ad69c071-...` : EasyOCR 8 lignes, `invoice`, `qwen2.5:1.5b` |
| Upload `.json` | HTTP 415 |
| README / `.env.example` | Présents ; commandes PostgreSQL copie C:, backend, frontend |

## React

Défaut réel restant : sous 390 px, la barre de recherche était réduite à « Reche ».  
Correction limitée à `frontend\src\styles\global.css` (média 860 px). Après correction, le placeholder redevient lisible.

## PostgreSQL

Service de travail instable, sans reset :
- 18:08 et 18:46 : crash backend `0xC0000005` / `0xC0000006`, restauration automatique, connexions reprises.
- 18:29 : échecs `autovacuum worker` `CreateProcess` fichier introuvable.
- Données relues après restauration : documents et corrections toujours présents.
- Original `F:\PostgreSQL\data` non touché.

## Pipeline OCR / Qwen

- Relecture d'un traitement réel déjà persisté aujourd'hui : oui.
- Nouveau `POST /process?wait=true` sur `511a044d-a54c-4616-91f1-1c9211db798e` à 18:50 : le processus FastAPI s'est arrêté. Dump `python.exe.28212.dmp` 39 943 863 octets. Document ensuite marqué `failed` au redémarrage : traitement interrompu.
- LayoutLM / Donut : non exécutés. RAM libre ~1,8-2,5 Go, seuil Donut 5500 Mo. `executed: false`.
- Mistral : non chargé. Ollama ne liste que `qwen2.5:1.5b`.

## Tests réellement exécutés

- pytest backend synthétique : 18 passed (`test_file_security`, `test_workflow`, `test_api_documents`, `test_field_corrections`).
- pytest IA léger depuis F: : 25 passed, 1 failed.
  - Échec : `test_damaged_pdf_fails_without_invented_text` tente d'écrire `F:\Temp\idp_damaged_2026-12-20.pdf` → `PermissionError`. F: protégé en écriture. Le second test du même fichier a ensuite passé.
- `test_real_pipeline.py` : non relancé ; l'échec access violation torch/EasyOCR de la reprise précédente n'a pas été rejoué. Le nouvel essai live a aussi arrêté le backend.

## MongoDB / automatisation

CDC relu : MongoDB est cité, répartition PostgreSQL/MongoDB non fixée.  
`C:\Program Files\MongoDB\Server\8.2` : `data` et `log`, pas `mongod.exe`. Port 27017 fermé. MongoDB non ajouté.  
n8n / Celery / Redis absents. Workflow FastAPI observé : upload, process, persistance, `pending_review`, correction.

## Démo

README racine, `backend\README.md`, `frontend\README.md`, `backend\.env.example`, `frontend\.env.example` relus.  
Services encore nécessaires : PostgreSQL copie C:, FastAPI port 8000, React 5173, Ollama `qwen2.5:1.5b`.

## Problèmes restants

- F: dirty / Full Repair Needed / lecture seule. Non réparé.
- C: ~0,16 Go libres en fin de continuation. Crash dumps Python/PostgreSQL présents dans `C:\Users\info\AppData\Local\CrashDumps`.
- Copie FUNSD incomplète sur C:.
- PostgreSQL de travail a crashé puis récupéré tout seul.
- Nouveau passage EasyOCR+Qwen a arrêté FastAPI ; le document `511a044d-...` est en `failed`.
- LayoutLM, Donut, PaddleOCR, Mistral, MongoDB, n8n, Celery non exécutés.
- `test_real_pipeline.py` non rejoué.

## Pour retrouver un fonctionnement normal sur F: — ne pas exécuter maintenant

1. Sauvegarder hors de cette machine : projet F:, `F:\PostgreSQL\data`, `F:\idp-envs`, `F:\idp-models`, modèles EasyOCR, sauvegardes du 18 décembre, et la copie de travail C:.
2. Séparer le boîtier Realtek RTL9210B-CG du SSD interne. Ne pas formater. Ne pas lancer CHKDSK tant que la sauvegarde hors machine n'est pas faite.
3. Réparer F: seulement après sauvegarde vérifiée, depuis une machine saine, sans réinitialiser PostgreSQL.
4. Ensuite seulement : recopier le frontend C: vers F: si l'écriture est revenue, et revérifier les services.
