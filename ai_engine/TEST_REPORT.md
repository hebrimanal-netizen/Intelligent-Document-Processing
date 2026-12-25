# Rapport de tests

Interpréteur : `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`  
Répertoire : `C:\Users\info\Intelligent-Document-Processing`  
Les tests réels appellent EasyOCR et Ollama. Les tests unitaires ne simulent pas un pipeline complet.

## Tests unitaires

Commande :

```text
python -m pytest tests/ai/test_preprocessing.py tests/ai/test_cleaning.py tests/ai/test_paddle_interface.py tests/ai/test_schemas_grounding.py tests/ai/test_metrics.py tests/ai/test_document_ai_availability.py tests/ai/test_tesseract_engine.py -q --tb=line
```

Résultat sur le code final : **16 passed, 1 warning, 2.26s**.

Le premier lancement de cette commande avait **1 failed, 15 passed**. `cer("kitten", "sitting")` vaut 0,5 (3 éditions / 6 caractères de référence), pas 3/7. Le test attendait le mauvais dénominateur. Il a été corrigé, puis la commande ci-dessus a été relancée.

`tests/ai/test_document_ai_availability.py` a été relancé seul après la lecture de `torch/version.py` : **1 passed, 1.17s**.

## Tests réels

Commande, exécutée après la lecture de la version CPU de torch :

```text
python -m pytest tests/ai/test_real_invoice.py tests/ai/test_real_other_documents.py tests/ai/test_real_cdc.py -q --tb=line
```

Résultat : **6 passed, 32 warnings, 599.49s**.

| Test | Fichier de sortie |
| --- | --- |
| Facture PDF fixture | `tests/ai/last_real_run.json` |
| PNG, rendu de cette facture, pas une photo | `tests/ai/real_invoice_png.json` |
| Contrat généré | `tests/ai/real_generated_contract.json` |
| Formulaire généré | `tests/ai/real_generated_form.json` |
| Document administratif généré | `tests/ai/real_generated_administrative.json` |
| Cahier des charges hors dépôt | `tests/ai/real_cdc.json` |

PaddleOCR et les modèles de document sont testés sur leur disponibilité réelle : non installés, non exécutés. Aucun test mocké n’est présenté comme preuve de bout en bout.

Les warnings viennent de la quantification EasyOCR/torch et de `pin_memory` sans GPU. Ils ne changent pas les assertions.
