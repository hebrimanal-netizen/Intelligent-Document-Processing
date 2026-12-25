# Documentation API

Base locale : `http://127.0.0.1:8000`

Documentation interactive : `http://127.0.0.1:8000/docs`

Les routes ci-dessous sont celles exposées par l'instance FastAPI vérifiée le 25 décembre 2026. Une session est requise sauf pour la santé et la connexion.

## Santé et session

| Méthode | Route | Rôle |
| --- | --- | --- |
| GET | `/api/health` | État du backend, de la base, du stockage et du pipeline |
| POST | `/api/auth/login` | Connexion par identifiant |
| POST | `/api/auth/logout` | Fin de session |
| GET | `/api/auth/me` | Compte courant |
| GET/POST | `/api/auth/users` | Liste et création de comptes, administrateur |
| DELETE | `/api/auth/users/{user_id}` | Suppression de compte, administrateur |

## Documents

| Méthode | Route | Rôle |
| --- | --- | --- |
| GET | `/api/documents` | Liste des documents actifs |
| POST | `/api/documents/upload` | Import PDF, JPG, JPEG, PNG |
| GET | `/api/documents/{document_id}` | Fiche |
| GET | `/api/documents/{document_id}/result` | Résultat de traitement |
| GET | `/api/documents/{document_id}/status` | État |
| GET | `/api/documents/{document_id}/file` | Fichier |
| GET | `/api/documents/{document_id}/original` | Original |
| GET | `/api/documents/{document_id}/download` | Export JSON |
| POST | `/api/documents/{document_id}/process` | Lancer le traitement |
| POST | `/api/documents/{document_id}/reprocess` | Retraiter |
| POST | `/api/documents/{document_id}/corrections` | Corriger un champ |
| GET | `/api/documents/{document_id}/fields` | Champs |
| GET | `/api/documents/{document_id}/mongo` | Copie MongoDB |
| GET | `/api/documents/{document_id}/workflow` | Workflow du document |
| POST | `/api/documents/{document_id}/workflow/run` | Exécuter le workflow |

## Tableau de bord, validation, tâches

| Méthode | Route | Rôle |
| --- | --- | --- |
| GET | `/api/dashboard/stats` | Statistiques réelles |
| GET | `/api/notifications` | Notifications |
| POST | `/api/notifications/{notification_id}/ack` | Accuser réception |
| GET | `/api/workflows/summary` | Synthèse des workflows |
| POST | `/api/workflows/run-processed` | Relancer les workflows des documents traités |
| GET | `/api/tasks/status` | Redis et workers Celery |
| GET | `/api/tasks/{task_id}` | Suivi d'une tâche |

## Services optionnels

| Méthode | Route | Rôle |
| --- | --- | --- |
| GET | `/api/models/status` | Disponibilité des moteurs optionnels |
| POST | `/api/models/layoutlmv3/{document_id}` | Analyse secondaire. Ne remplace pas le classifieur de production |
| POST | `/api/models/donut/{document_id}` | File Celery si un worker répond, sinon exécution directe. Ne remplace pas EasyOCR |

Ces routes techniques ne sont pas affichées comme liste de modèles sur l'écran principal.
