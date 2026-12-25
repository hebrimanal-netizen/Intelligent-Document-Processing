# Intelligent Document Processing

Plateforme locale de lecture, classement, extraction et validation de factures, contrats, formulaires et documents administratifs.

Interface finale : React. Backend : FastAPI. Base de travail : PostgreSQL. `unknown` est un refus de classification, pas une cinquième catégorie. Un champ absent reste vide.

Projet : `C:\Users\info\Intelligent-Document-Processing`

État vérifié le 25 décembre 2026 : **40 documents actifs**, **7 supprimés**. Conformité du barème de 20 exigences : **18 / 20 = 90 %**. Le projet n'est pas déclaré terminé.

## 1. Présentation

L'application reçoit un PDF, un JPG, un JPEG ou un PNG, lit le document, propose une catégorie, extrait les champs utiles, conserve le résultat et permet une revue humaine.

Les chiffres du tableau de bord viennent du serveur. Aucune statistique n'est simulée.

## 2. Objectifs

- Lire automatiquement les documents.
- Analyser les documents.
- Extraire et structurer les informations importantes avec un modèle de langage local.
- Conserver les données exploitables.
- Déclencher la validation, le classement, l'archivage ou le signalement.

## 3. Périmètre documentaire

Catégories métier : facture, contrat, formulaire, document administratif.

Formats acceptés : PDF, JPG, JPEG, PNG. Taille maximale : 20 Mo.

Un reçu n'est pas une facture. Un document illisible ou trop incertain est refusé (`unknown`) et envoyé en revue.

## 4. Architecture

| Couche | Emplacement |
| --- | --- |
| Interface React | `frontend` |
| API FastAPI | `backend` |
| Pipeline | `ai_engine` |
| PostgreSQL de travail | `var\pgdata`, base `idp` |
| Base de tests | `idp_test` |
| MongoDB | `127.0.0.1:27017` |
| Redis | `127.0.0.1:6379` |
| Ollama | `127.0.0.1:11434`, modèle `qwen2.5:1.5b` |
| Fichiers originaux | `backend\storage` |

Une seule instance FastAPI écoute le port 8000. L'interface de développement écoute le port 5173.

Détail : `ARCHITECTURE_PROJET.md`.

## 5. Technologies réellement utilisées

Utilisées dans le système livré : Python, FastAPI, React, PostgreSQL, MongoDB, Redis, Celery, n8n, EasyOCR, Tesseract, Qwen via Ollama.

Présents, mesurés, et non substitués au chemin de production :

- PaddleOCR : lecture réelle via un interpréteur dédié, EasyOCR reste le moteur par défaut, repli EasyOCR si aucun texte n'est lu.
- LayoutLMv3 : service secondaire, encodeur gelé, tête logistique. Ce n'est pas un fine-tuning. Il ne remplace pas le classifieur TF-IDF de production.
- Donut : poids présents, inférence autonome déjà mesurée. Le service FastAPI/Celery existe. L'inférence de production n'est pas déclarée intégrée : la mémoire libre actuelle est sous le seuil de chargement.

Llama et Mistral ne sont pas le modèle d'extraction en service. Le modèle local utilisé est Qwen2.5:1.5b.

Docker Compose n'est pas utilisé.

## 6. Prérequis

- Windows, Python 3.11
- Node.js pour l'interface React
- PostgreSQL, base de travail `var\pgdata`
- Ollama avec `qwen2.5:1.5b`
- Environnement `F:\idp-envs\backend`
- Poids EasyOCR déjà présents
- Pour PaddleOCR : `F:\idp-envs\paddle`
- Pour LayoutLMv3 et Donut : `F:\idp-envs\dl` et les poids sous `F:\IDP_Models`

Ne pas réinitialiser PostgreSQL. Ne pas utiliser `drop_all` sur la base `idp`. Ne pas toucher à `F:\PostgreSQL\data`.

## 7. Installation

Les environnements et les poids lourds sont déjà en place sur cette machine. Ne pas retélécharger les poids.

```powershell
# Backend
cd C:\Users\info\Intelligent-Document-Processing\backend
# Copier .env.example vers .env puis renseigner les valeurs locales. Ne pas publier .env.

# Frontend
cd C:\Users\info\Intelligent-Document-Processing\frontend
# Ne pas relancer npm install si node_modules est déjà présent.
```

Dépendances : `DEPENDANCES.md`, `backend\requirements.txt`, `ai_engine\requirements.txt`, `frontend\package.json`.

## 8. Configuration

Modèles sans secret :

- `.env.example` à la racine
- `backend\.env.example`
- `frontend\.env.example`

Le fichier réel `backend\.env` reste local. Il n'est pas un livrable.

Variables principales : `DATABASE_URL`, `TEST_DATABASE_URL`, `STORAGE_DIR`, `IDP_TEMP_DIR`, `OLLAMA_HOST`, `OLLAMA_MODEL`, `IDP_BOOTSTRAP_USERNAME`, `IDP_BOOTSTRAP_PASSWORD`, `IDP_JWT_SECRET`.

Les tests refusent la base `idp` et n'utilisent que `idp_test`. Ils ne font pas `drop_all`.

## 9. Lancement

Si les services tournent déjà, ne pas en démarrer un second.

```powershell
powershell -ExecutionPolicy Bypass -File C:\Users\info\Intelligent-Document-Processing\start-idp.ps1
powershell -ExecutionPolicy Bypass -File C:\Users\info\Intelligent-Document-Processing\start-optional-services.ps1
```

- Interface : http://127.0.0.1:5173
- API : http://127.0.0.1:8000
- Documentation interactive : http://127.0.0.1:8000/docs

Guide : `GUIDE_INSTALLATION.md` dans le dossier de livraison, et `GUIDE_UTILISATION.md`.

## 10. Utilisation de l'interface

1. Se connecter.
2. Lire le tableau de bord : totaux, catégories, activité récente, état global du service.
3. Importer un document. La lecture standard est le choix par défaut.
4. Ouvrir la fiche : aperçu, texte lu, catégorie, champs, correction, validation.
5. Traiter la file de validation.
6. Consulter l'automatisation et les archives.

L'écran principal montre les données métier. Les journaux techniques restent côté serveur.

Parcours de démonstration : `GUIDE_DEMONSTRATION_SOUTENANCE.md`.

## 11. Pipeline de traitement

1. Import et contrôle du format.
2. Lecture du document.
3. Classement.
4. Extraction locale.
5. Enregistrement PostgreSQL, copie MongoDB lorsque MongoDB répond.
6. File de validation si un champ manque ou si la catégorie est refusée.
7. Décision humaine : valider, laisser à vérifier, ou rejeter.

Celery peut exécuter le traitement. n8n appelle FastAPI pour le workflow de validation.

## 12. OCR

EasyOCR est le moteur de production par défaut.

Tesseract peut être choisi comme lecture alternative.

PaddleOCR peut être choisi comme lecture complémentaire. S'il ne produit aucun texte utilisable, EasyOCR est utilisé. EasyOCR n'est pas remplacé.

Preuve PaddleOCR du 25 décembre 2026 : facture ACME lue, 156 caractères, texte FAC-001. Quatre documents réels de test ont aussi été lus. Voir `D:\IDP-Backup\livraison\paddleocr_engine_real_docs_2026-12-25.json`.

## 13. Classification

Le classifieur TF-IDF de production a trois classes : contrat, formulaire, document administratif. Il n'a pas de classe facture entraînée. SHA-256 : `307d2b125dcd2915e37ed52a76404472610186b4cf219dd7208597c7b815e2b4`.

Une facture affichée Facture vient des règles de titre déjà présentes et de Qwen. Le score diagnostique TF-IDF peut rester `form`. Aucune règle n'a été ajoutée pour forcer la catégorie facture.

Les candidats 4 classes mesurés le 25 décembre 2026 reconnaissent le jeu MIDD, mais 0 facture live sur 10 et 0 PDF Zenodo sur 2. Ils n'ont pas été intégrés. Le TF-IDF de production est conservé.

LayoutLMv3 a été remesuré sur le même protocole. Il n'est pas meilleur que le TF-IDF de production sur ce test. Il n'est pas le classifieur de production.

## 14. Extraction et validation

Qwen extrait les champs. Un champ absent reste `null`. Exemple vérifié : facture FAC-001, fournisseur ACME SA, date d'échéance vide.

La revue humaine peut corriger un champ. La valeur initiale et la valeur corrigée sont conservées.

## 15. Automatisation

- Celery et Redis exécutent les tâches de traitement.
- n8n lit les documents via FastAPI.
- MongoDB conserve une copie exploitable lorsque le service répond.

L'exécution n8n 17 a déjà couvert les quatre catégories. Cette preuve est conservée dans le dossier de livraison.

## 16. API

Les routes réellement exposées sont listées dans `DOCUMENTATION_API.md` et dans http://127.0.0.1:8000/docs.

L'authentification utilise un identifiant et un mot de passe. Les routes documents, tableau de bord, workflows et modèles optionnels exigent une session.

## 17. Tests

Les tests backend utilisent uniquement `idp_test`.

Dernière passe utile :

- tests IA ciblés : 32 passed
- tests backend unitaires sur `idp_test` : 30 passed
- construction React : succès
- pipeline réel déjà mesuré plus tôt : 6 passed, production ensuite 40 actifs / 7 supprimés

Détail : `RAPPORT_TESTS_FINAL.md`.

## 18. Données, modèles et conservation

Documents de production : 40 actifs, 7 supprimés. Ne pas revenir à un décompte antérieur.

Les poids volumineux restent hors dépôt :

- EasyOCR : `F:\Intelligent-Document-Processing\models\easyocr`
- PaddleOCR : `F:\Intelligent-Document-Processing\models\paddleocr`
- LayoutLMv3 : `F:\IDP_Models\LayoutLMv3\models\microsoft-layoutlmv3-base`
- Donut : `F:\IDP_Models\Donut\models\naver-clova-ix-donut-base`
- TF-IDF : `D:\IDP-Backup\training\business_classifier_final_2026-12-23\business_tfidf_logreg.joblib`

Sauvegarde du classifieur : `D:\IDP-Backup\training\backup_before_final_2026-12-25\business_tfidf_logreg.joblib`

## 19. Limites et conformité

Non satisfait dans le barème de 20 exigences :

- classe facture TF-IDF opérationnelle ;
- LayoutLMv3 comme classifieur intégré.

Autres limites honnêtes :

- PaddleOCR est utilisable, il n'est pas le moteur par défaut.
- Donut n'a pas été rechargé pendant cette passe : mémoire libre inférieure à 5500 Mo. Le service FastAPI/Celery a répondu et a refusé le chargement. Ce n'est pas une intégration de production.
- LayoutLMv3 a classé la facture live en formulaire. Le classifieur de production n'a pas été remplacé.
- Llama et Mistral ne sont pas en service.
- Aucune URL Git distante n'est configurée. Aucun dépôt public n'a été créé. Rien n'a été poussé.
- La vidéo finale commentée n'existe pas. Des captures réelles et le script de soutenance sont fournis.

Le pourcentage réel reste **90 %**.
