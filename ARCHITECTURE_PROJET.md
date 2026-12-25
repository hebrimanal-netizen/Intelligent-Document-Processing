# Architecture du projet

Date : 25 décembre 2026.

## Vue d'ensemble

```
React 5173  ->  FastAPI 8000  ->  PostgreSQL idp
                     |        ->  MongoDB
                     |        ->  Redis / Celery
                     |        ->  n8n
                     +------>  pipeline ai_engine
                                  EasyOCR par défaut
                                  Qwen via Ollama
                                  TF-IDF 3 classes
```

## Dossiers

- `frontend` : interface React
- `backend` : API, authentification, persistance, tâches
- `ai_engine` : lecture, classement, extraction
- `tests` : tests IA
- `backend\tests` : tests API sur `idp_test`
- `var\pgdata` : PostgreSQL de travail
- `backend\storage` : fichiers originaux

## Pipeline

1. Import contrôlé.
2. Lecture. EasyOCR par défaut. Tesseract ou PaddleOCR seulement s'ils sont choisis. Repli EasyOCR si la lecture choisie ne produit aucun texte.
3. Classement TF-IDF 3 classes, règles de titre déjà présentes, Qwen.
4. Extraction Qwen. Champ absent = `null`.
5. Enregistrement PostgreSQL.
6. Validation humaine.

LayoutLMv3 et Donut sont des services secondaires. Ils ne remplacent pas le classifieur TF-IDF ni EasyOCR. Ils ne sont pas chargés ensemble.

## Ce qui n'est pas l'architecture livrée

- Streamlit n'est pas l'interface finale.
- Docker Compose n'est pas utilisé.
- La base `F:\PostgreSQL\data` n'est pas la base de travail.
