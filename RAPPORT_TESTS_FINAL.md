# Rapport de tests final

Date : 25 décembre 2026.

Aucune métrique n'est inventée. Les tests backend ont utilisé uniquement `idp_test`. La base `idp` n'a pas été réinitialisée. `drop_all` n'a pas été utilisé.

## Protection

- Base de travail : `idp`
- Documents après les vérifications de cette passe : **40 actifs**, **7 supprimés**
- SHA-256 du TF-IDF de production inchangé : `307d2b125dcd2915e37ed52a76404472610186b4cf219dd7208597c7b815e2b4`

## Tests exécutés pendant cette reprise

| Suite | Résultat |
| --- | --- |
| `tests/ai/test_paddle_interface.py`, disponibilité Document AI, poids locaux, garde des modèles lourds, classifieur métier | 32 passed, 0 failed |
| Backend unitaire `idp_test` : modèles API, documents, sécurité fichiers, corrections, workflows, retraitement, isolation pipeline | 30 passed, 0 failed |
| Construction React `tsc --noEmit && vite build` | succès |

Une suite IA complète a été relancée. Au moment de la rédaction elle n'avait pas encore rendu de total final. Elle n'est donc pas comptée ici.

## Tests déjà mesurés plus tôt le 25 décembre 2026

| Suite | Résultat |
| --- | --- |
| Tests IA unitaires | 68 passed, 0 failed |
| Backend unitaire `idp_test` | 28 passed, 0 failed |
| `backend/tests/test_real_pipeline.py` | 6 passed, 700,95 s, conftest sans `drop_all` |

Ces totaux antérieurs restent des preuves datées. Ils ne sont pas additionnés aux 32 et 30 de cette reprise.

## Vérifications live

- Santé FastAPI : 200, statut `ok`
- Interface React : 200
- OpenAPI : routes `/api/models/status`, `/api/models/layoutlmv3/{document_id}`, `/api/models/donut/{document_id}` présentes
- PaddleOCR : facture ACME lue, 156 caractères, moteur `paddleocr`, EasyOCR toujours défaut
- LayoutLMv3 via FastAPI sur `demo_retest10_invoice.pdf` : exécuté, prédiction `form`, `replaces_tfidf=false`, classifieur de production `tfidf`. La fiche est restée Facture.
- Donut via FastAPI et Celery : tâche `6702603f-3855-4049-b349-668e4f028015`, état SUCCESS, exécution refusée, mémoire libre 2522,1 Mo sous 5500 Mo
- Tableau de bord : 40 documents, 40 traités, 23 à valider, 6 validés, 1 rejeté, 8 échecs

## Interface

Après restauration de la correction d'écran :

- tableau de bord métier, 40 documents
- paramètres sans liste de modèles
- fiche facture : Facture, ACME SA, FAC-001, date d'échéance vide
- boutons d'analyse et de lecture complémentaires sans nom de modèle

## Ce qui n'a pas été rejoué

`test_real_pipeline.py` n'a pas été relancé pendant cette reprise. La preuve antérieure de 6 passed est conservée.
