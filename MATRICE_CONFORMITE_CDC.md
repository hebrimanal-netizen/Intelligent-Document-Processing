# Matrice de conformité CDC

État au 25 décembre 2026. Le projet n'est pas déclaré terminé. **40 documents actifs**, **7 supprimés**.

Barème inchangé : 20 exigences. Fait = 1, non = 0.

Le cahier des charges original a été relu : `C:\Users\info\Desktop\NLP\cahier des charge nlp.pdf`.

| Exigence | État | Preuve |
| --- | --- | --- |
| Application React + FastAPI + PostgreSQL | Fait | santé 200, FastAPI unique port 8000 |
| Authentification | Fait | Admin |
| Import PDF/JPG/PNG | Fait | PDF et PNG actifs ; JPEG lu hors base |
| OCR EasyOCR | Fait | chemin de production, défaut conservé |
| Classification 4 catégories | Fait | Qwen et règles de titre déjà présentes |
| Classe facture TF-IDF | Non | candidats 0/10 live, production conservée |
| Extraction Qwen | Fait | FAC-001, due_date null |
| Champ absent non inventé | Fait | due_date null |
| Validation humaine | Fait | pending_review |
| unknown = refus | Fait | 11 refus |
| MongoDB | Fait | ping, collections présentes |
| Redis | Fait | ping |
| Celery | Fait | pong, tâche `idp.donut_infer` enregistrée |
| n8n contre FastAPI | Fait | exécution 17 success |
| n8n quatre catégories | Fait | exécution 17 |
| LayoutLMv3 classifieur intégré | Non | service secondaire seulement ; F1 0,95616 < TF-IDF 1,0 ; ACME prédit form |
| Donut inférence | Fait | sortie FAC-001 standalone déjà mesurée ; service FastAPI/Celery ajouté, chargement refusé sous 5500 Mo |
| Tests automatisés | Fait | conftest sécurisé ; tests backend idp_test ; PaddleOCR unitaire |
| Documentation | Fait | README 19 rubriques, guides, API |
| Conservation des documents | Fait | 40 actifs, 7 supprimés |

## Calcul

18 faites + 2 non faites = 18 / 20 = **90 %**.

Les deux exigences non faites restent : classe facture TF-IDF opérationnelle ; LayoutLMv3 classifieur intégré.

PaddleOCR, le service LayoutLMv3 et le service Donut améliorent l'exécution. Ils ne ferment pas ces deux exigences.
