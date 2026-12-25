# Guide de démonstration soutenance

Ouvrir http://127.0.0.1:5173 et se connecter avec `Admin`. Le mot de passe n'est pas écrit ici.

État : **40 documents actifs**, **7 supprimés**. FastAPI unique, santé `ok`. Interface finale : React.

## Documents à montrer

- `demo_retest10_invoice.pdf` — Facture, FAC-001, date d'échéance vide
- `demo_retest10_contract.pdf` — Contrat, CTR-2026-14
- `demo_retest10_form.pdf` — Formulaire, Leave Request
- `demo_retest10_administrative.pdf` — Administratif, ADM-7781

## Parcours

1. Tableau de bord : 40 documents, catégories, état du service.
2. Fiche facture : champs extraits, date d'échéance vide.
3. Contrats, formulaires, documents administratifs.
4. Validation humaine.
5. Automatisation.
6. Paramètres : compte, thème, état du service.

## Ce qui est prouvé

- Lecture, extraction, validation, PostgreSQL, MongoDB, Celery, Redis
- n8n exécution 17 : quatre catégories lues depuis FastAPI
- PaddleOCR : lecture réelle de la facture ACME, non défaut
- LayoutLMv3 : service FastAPI appelé, prédiction formulaire sur la facture live, TF-IDF conservé
- Donut : service FastAPI/Celery appelé ; chargement refusé faute de mémoire pendant cette passe
- TF-IDF de production conservé, SHA-256 inchangé

## Ce qu'il ne faut pas dire

- Ne pas dire que le TF-IDF de production a une classe facture entraînée.
- Ne pas dire que LayoutLMv3 est fine-tuné, intégré comme classifieur, ou meilleur que le TF-IDF.
- Ne pas dire que Donut est un moteur de production.
- Ne pas dire que le projet est terminé.
- Conformité actuelle : 90 %.
- La vidéo finale commentée n'existe pas.
