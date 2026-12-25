# Dépendances

## Backend

Fichier : `backend\requirements.txt`

FastAPI, Uvicorn, SQLAlchemy, Alembic, psycopg2, Pydantic, python-dotenv, python-multipart, httpx, pytest, pymongo, redis, celery.

Interpréteur de travail : `F:\idp-envs\backend\Scripts\python.exe`

## Pipeline

Fichier : `ai_engine\requirements.txt`

NumPy, OpenCV, Pillow, PyMuPDF, Pydantic, httpx, EasyOCR, pytesseract, pytest, scikit-learn, joblib.

PaddleOCR n'est pas installé dans l'interpréteur backend. Il s'exécute dans `F:\idp-envs\paddle`.

LayoutLMv3 et Donut s'exécutent dans `F:\idp-envs\dl`, qui contient torch et transformers.

## Interface

Fichier : `frontend\package.json`

React 18, React Router, Framer Motion, Vite, TypeScript.

## Services locaux

- PostgreSQL 5432
- MongoDB 27017
- Redis 6379
- n8n 5678
- Ollama 11434
- FastAPI 8000
- React 5173

Docker Compose n'est pas utilisé.
