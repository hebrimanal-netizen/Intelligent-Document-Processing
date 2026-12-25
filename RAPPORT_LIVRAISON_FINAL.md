# Rapport de livraison final — 25 décembre 2026

Projet : `C:\Users\info\Intelligent-Document-Processing`

Livraison : `D:\IDP-Backup\livraison`

Le projet n'est pas déclaré terminé. Conformité recalculée : **90 %** (18/20).

## Protection vérifiée

- Chemins projet et livraison accessibles
- PostgreSQL de travail : `var\pgdata`, base `idp`
- **40 documents actifs**, **7 supprimés**
- Classifieur production et sauvegarde : SHA-256 `307d2b125dcd2915e37ed52a76404472610186b4cf219dd7208597c7b815e2b4`
- `backend/tests/conftest.py` refuse `idp` et n'appelle pas `drop_all`
- Services : FastAPI 8000, React 5173, PostgreSQL 5432, MongoDB 27017, Redis 6379, n8n 5678, Ollama 11434

## Travaux de cette passe

### PaddleOCR

Environnement dédié vérifié : paddle 2.6.2, paddleocr 2.8.1. EasyOCR reste dans l'interpréteur backend. PaddleOCR n'y a pas été installé.

Service : `ai_engine/ocr/paddle_ocr_cli.py` + sous-processus. Choix de moteur dans l'API et l'import React. Repli EasyOCR si aucun texte.

Test réel sur `tests/ai/fixtures/sample_invoice_rendered.png` :

- CLI : 8 lignes, texte ACME complet
- `PaddleOCREngine` : 8 lignes, 17,64 s, RAM 1991,6 → 1969,2 Mo, `paddle` non importé dans le backend
- Preuve : `D:\IDP-Backup\livraison\preuves_livraison_2026-12-25\paddle_engine_subprocess_2026-12-25.json`

EasyOCR reste le défaut.

### LayoutLMv3

Poids réutilisés. Encodeur gelé, tête logistique. Pas un fine-tuning.

Remesures conservées : F1 1,0 (3 classes, n=70) et F1 0,95616 (tête 4 classes sur le même test 3 classes). TF-IDF 1,0 sur ce sous-ensemble. Non meilleur, donc pas classifieur de production.

Service FastAPI/React ajouté. Appel réel sur la fixture ACME : prédit `form` (0,9998). Preuve : `layoutlmv3_service_call_2026-12-25.json`.

### Donut

Service FastAPI + Celery `idp.donut_infer` avec `task_id`, JSON et affichage React. Verrou pour ne pas charger LayoutLMv3 et Donut ensemble.

Appel de service du 25 décembre : RAM 1906,3 Mo, sous le seuil 5500 Mo, donc non chargé. Aucun texte inventé. L'inférence standalone déjà mesurée (FAC-001, 180,13 s) n'est pas une exécution de production.

### Factures

Comparaison déjà mesurée conservée. Candidats 0/10 live. Production TF-IDF conservée. Pas de règle forçant invoice. Pas de reçus comme factures.

### Pipeline et frontend

FastAPI redémarré. Celery recharge `idp.donut_infer`. GET `/api/health` expose les statuts EasyOCR, Tesseract, PaddleOCR, TF-IDF, Qwen, LayoutLMv3, Donut.

## Conformité

Barème inchangé, 20 exigences. 18 faites, 2 non faites : classe facture TF-IDF ; LayoutLMv3 classifieur intégré.

## Git

`master`, aucun commit au début, toujours aucun remote. Préparation locale seulement. Push impossible sans URL et visibilité GitHub.

## Vidéo

ffmpeg absent. Aucune vidéo finale avec voix réelle n'est déclarée.

## Limites

Voir README section 18.
