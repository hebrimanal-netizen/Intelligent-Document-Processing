# Rapport modèles de document

Statut : **unavailable / non exécuté**. Aucun passage avant n’a été lancé. Ce n’est ni une classification ni une extraction.

Contrôle du 2026-12-07, sans téléchargement de poids.

| Modèle | Identifiant | Taille déjà mesurée | Fichier local |
| --- | --- | --- | --- |
| LayoutLM | `microsoft/layoutlm-base-uncased` | `pytorch_model.bin` Content-Length 453 093 832 | absent |
| Donut | `naver-clova-ix/donut-base` | `pytorch_model.bin` Content-Length 809 168 699. `model.safetensors` a répondu 404 | absent |

`transformers` n’est pas installé. Torch installé : `2.13.0+cpu` (`torch/version.py`, `cuda = None`). Pas de GPU NVIDIA utilisé. RAM de la machine : 15,65 Go au total ; la mémoire libre était souvent entre 2 et 3,7 Go pendant ces contrôles. Disque C : environ 5,8 à 6,5 Go libres au dernier contrôle de cette session. Disque F : environ 47,8 Go libres. Le disque D : n’a pas été utilisé.

`analyze_document` ne charge pas ces modèles. Le bloc `document_analysis.status` reste `not_run`. Les blocs `layoutlm` et `donut` restent `status: unavailable` et `executed: false`. Le pipeline est donc `partial` quand l’OCR et le LLM ont tourné.

Commandes à lancer seulement après une autorisation explicite, parce que chaque fichier dépasse 50 Mo :

```text
pip install transformers
huggingface-cli download microsoft/layoutlm-base-uncased --local-dir F:\idp-models\layoutlm
huggingface-cli download naver-clova-ix/donut-base --local-dir F:\idp-models\donut
```

`run_layoutlm` et `run_donut` existent et forcent `local_files_only=True`. Elles n’ont pas été appelées.
