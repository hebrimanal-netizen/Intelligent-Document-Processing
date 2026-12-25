# Guide d'utilisation

Projet : `C:\Users\info\Intelligent-Document-Processing`

## Lancement

Si les services tournent déjà, ne pas en démarrer un second.

```powershell
powershell -ExecutionPolicy Bypass -File C:\Users\info\Intelligent-Document-Processing\start-idp.ps1
```

- Interface : http://127.0.0.1:5173
- API : http://127.0.0.1:8000
- Identifiant : `Admin`
- Le mot de passe n'est pas écrit ici.

État actuel : **40 documents actifs**, **7 supprimés**.

## Parcours

1. Tableau de bord : totaux, catégories, activité récente, état du service.
2. Import PDF, JPG, JPEG, PNG. La lecture standard est le choix par défaut.
3. Fiche document : aperçu, texte lu, catégorie, champs, correction.
4. Validation humaine.
5. Automatisation et archives.

L'écran principal montre les données métier. Les journaux techniques restent côté serveur.

## Classement facture

Une facture affichée Facture vient des règles de titre déjà présentes et de Qwen. Le TF-IDF de production n'a pas de classe facture. Un score diagnostique formulaire peut coexister avec la catégorie affichée Facture.

## Documents de démonstration

- `demo_retest10_invoice.pdf` — Facture, FAC-001, date d'échéance vide
- `demo_retest10_contract.pdf` — Contrat
- `demo_retest10_form.pdf` — Formulaire
- `demo_retest10_administrative.pdf` — Document administratif
