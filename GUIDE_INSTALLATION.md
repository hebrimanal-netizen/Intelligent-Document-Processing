# Guide d'installation

Projet : `C:\Users\info\Intelligent-Document-Processing`

## Prérequis présents

- Python 3.11.9 : `F:\idp-envs\backend`, `F:\idp-envs\paddle`, `F:\idp-envs\dl`
- Node pour le frontend React
- PostgreSQL de travail : `C:\Users\info\Intelligent-Document-Processing\var\pgdata`, base `idp`
- Base de tests : `idp_test`
- Ollama `qwen2.5:1.5b`
- Tesseract : `F:\Tesseract-OCR\tesseract.exe`

## Installation des paquets

```powershell
F:\idp-envs\backend\Scripts\python.exe -m pip install -r C:\Users\info\Intelligent-Document-Processing\backend\requirements.txt
F:\idp-envs\backend\Scripts\python.exe -m pip install -r C:\Users\info\Intelligent-Document-Processing\ai_engine\requirements.txt
cd C:\Users\info\Intelligent-Document-Processing\frontend
npm install
```

Ne pas installer PaddleOCR dans `F:\idp-envs\backend`. L'environnement `F:\idp-envs\paddle` est déjà présent.

## Configuration

Copier `.env.example` vers `backend\.env`. Renseigner `DATABASE_URL`, `TEST_DATABASE_URL` et `IDP_JWT_SECRET` en local. Ne pas committer `.env`.

## Modèles hors Git

- EasyOCR : `F:\Intelligent-Document-Processing\models\easyocr`
- PaddleOCR : `F:\Intelligent-Document-Processing\models\paddleocr`
- LayoutLMv3 : `F:\IDP_Models\LayoutLMv3\models\microsoft-layoutlmv3-base`
- Donut : `F:\IDP_Models\Donut\models\naver-clova-ix-donut-base`
- Classifieur : `D:\IDP-Backup\training\business_classifier_final_2026-12-23\business_tfidf_logreg.joblib`

Ne pas télécharger ces poids une seconde fois. Ne pas toucher à `F:\PostgreSQL\data`.

## Lancement

```powershell
powershell -ExecutionPolicy Bypass -File C:\Users\info\Intelligent-Document-Processing\start-idp.ps1
```

Docker Compose n'est pas utilisé.
