# Bilan IA et data science — 11 décembre 2026

Contrôle du 11 décembre 2026 sur la copie `F:\Intelligent-Document-Processing`. Le bilan du 10 décembre reste en place : `reports/FINAL_BILAN_AI_DS_10_12_2026.md`. Aucune preuve antérieure n’a été supprimée.

Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`. FUNSD non recalculé : CER 0.5569094704946305, WER 0.7694541964481126. PaddleOCR non relancé. Sa preuve reste `tests/ai/paddle_invoice_2026-12-10.json` (`executed` true, `comparison.exact_match` true sur la fixture). Quatre catégories. Aucun LLM cloud.

LayoutLM, Donut, Llama et Mistral restent bloqués. `executed` vaut false pour LayoutLM et pour Donut. Aucun `ollama pull`.

## Mesures

Mémoire physique libre, `Win32_OperatingSystem.FreePhysicalMemory`. Total visible : 16024,3 Mo. Seuil de réserve sur F: : 10 737 418 240 octets.

| Moment | RAM libre | F: libre |
| --- | --- | --- |
| Début, avant tout chargement | 1758,5 Mo (1 800 712 Ko) | 42 580 258 816 octets |
| Après le contrôle du venv, avant le test léger | 1854,7 Mo (1 899 228 Ko) | 42 580 193 280 octets |
| Décision LayoutLM, 2026-12-11 02:02:54 | 1582,9 Mo (1 620 940 Ko) | 42 575 663 104 octets |
| Décision Donut, juste après, 02:02:54 | 1589,8 Mo (1 627 948 Ko) | 42 575 659 008 octets |
| Décision Llama et Mistral, 02:02:54 | 1586,6 Mo (1 624 716 Ko) | 42 575 654 912 octets |

À la deuxième mesure, C: libre était 10 721 361 920 octets. Rien n’a été écrit dans le projet `C:\Users\info\Intelligent-Document-Processing`. Le cache `C:\Users\info\.cache\huggingface` est resté à 2 fichiers et 46 087 octets. `C:\Users\info\.cache\torch\hub\checkpoints\resnet18-f37072fd.pth` est resté à 46 830 571 octets, horodaté 2026-12-09 18:03:39. Aucun fichier de plus de 1 Mo n’est apparu sous `F:\Temp`, `F:\Intelligent-Document-Processing`, `F:\idp-data`, `F:\idp-envs` ou `F:\pip-cache`.

Variables de processus prévues pour un éventuel pip ou Hugging Face, sans téléchargement cette fois : `PIP_CACHE_DIR=F:\pip-cache`, `TEMP=F:\Temp`, `TMP=F:\Temp`, `HF_HOME=F:\idp-models\huggingface`, `HUGGINGFACE_HUB_CACHE=F:\idp-models\huggingface\hub`, `TRANSFORMERS_CACHE=F:\idp-models\huggingface\transformers`.

## LayoutLM — bloqué

Preuve : `F:\idp-data\results\layoutlm_inference_2026-12-11.json`. `executed` false, `status` blocked, `model_imported` false, `from_pretrained_called` false. Tokens, boîtes et logits : null.

La RAM au moment de la décision d’import est 1582,9 Mo, sous 3500 Mo. `transformers` et `torch` n’ont pas été importés pour le modèle. Pas de second essai.

Les poids étaient déjà sur F:. Taille relue : `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased\pytorch_model.bin`, 453 093 832 octets, égale à la taille attendue. La preuve du passage précédent est intacte : `F:\idp-data\results\layoutlm_one_page_2026-12-10.json`, 1 141 octets, dernière écriture 2026-12-11 01:18:30.

Le venv `F:\idp-envs\dl\Scripts\python.exe` (Python 3.11.9) contenait déjà les paquets attendus, lus par les métadonnées sans charger le modèle : transformers 4.46.3, tokenizers 0.20.3, huggingface-hub 0.26.5, safetensors 0.4.5. Torch 2.13.0+cpu est celui du Python système (`include-system-site-packages = true`), lu dans `torch\version.py` sans `import torch`. Aucun wheel installé aujourd’hui.

L’adaptateur de la copie, `ai_engine/document_ai/layoutlm_engine.py`, pointe vers `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased` et ne charge pas les poids à l’import. Le texte OCR déjà connu de la fixture (INVOICE, Supplier ACME SA, FAC-001, 2026-12-05, 10000, 2000, 12000, EUR) n’a pas été envoyé au modèle.

Test léger, une fois, interpréteur `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`, depuis la copie F: :

```text
pytest tests/ai/test_local_weights_not_loaded.py -q --tb=short -p no:cacheprovider
```

Résultat : **3 passed**, 0 failed, 2,13 s. Le test contrôle le chemin des poids, la taille du fichier, `executed` false, et l’absence de `torch` et de `transformers` dans `sys.modules`. Il n’appelle pas `from_pretrained`. Les 16 tests déjà verts n’ont pas été relancés.

LayoutLM n’est pas compté comme testé : l’inférence n’a pas eu lieu.

## Donut — bloqué

Preuve : `F:\idp-data\results\donut_inference_2026-12-11.json`. `executed` false, `status` blocked. Mesure prise après la décision LayoutLM. Aucun processus d’inférence LayoutLM n’était ouvert.

RAM 1589,8 Mo, sous 5500 Mo. Les poids `naver-clova-ix/donut-base` (809 168 699 octets) n’ont pas été téléchargés. `sentencepiece` n’a pas été installé. `F:\idp-models\donut` est absent. Un téléchargement de 809 168 699 octets aurait laissé 41 766 490 309 octets libres sur F:, au-dessus de la réserve de 10 Go. Le blocage est la RAM.

L’adaptateur `ai_engine/document_ai/donut_engine.py` était déjà là : `unavailable`, `executed` false, aucun texte inventé, aucun import de `transformers` à l’import du module. Il n’a pas été modifié. Le test léger ci-dessus le couvre aussi.

## Llama et Mistral — aucun pull

Preuve : `F:\idp-data\results\ollama_llama_mistral_2026-12-11.json`.

`ollama list`, en lecture seule : seule étiquette `qwen2.5:1.5b` (986 MB, identifiant `65ec06548149`). Le serveur déjà lancé est `C:\Users\info\AppData\Local\Programs\Ollama\ollama.exe serve`. Il n’a pas été redémarré. Qwen n’a pas été réécrit. Manifeste : `C:\Users\info\.ollama\models\manifests\registry.ollama.ai\library\qwen2.5\1.5b`. Blobs : 986 061 892 octets dans `C:\Users\info\.ollama\models\blobs`.

`OLLAMA_MODELS` est vide pour le processus, l’utilisateur et la machine. `F:\idp-models\ollama` n’existe pas. Un pull vers ce dossier n’est pas prouvé tant que le serveur déjà lancé garde le dossier par défaut sous `C:\Users\info\.ollama\models`. La config globale n’a pas été changée.

Llama `llama3.2:1b` : RAM 1586,6 Mo, sous 4000 Mo, et le stockage F: n’est pas prouvé. Pas de pull.

Mistral `mistral:7b` : RAM 1586,6 Mo, sous 8000 Mo, même contrainte de stockage. Pas de pull et pas de chargement en parallèle.

## Fichiers écrits

Tous sous F: :

- `F:\Intelligent-Document-Processing\tests\ai\test_local_weights_not_loaded.py`
- `F:\idp-data\results\layoutlm_inference_2026-12-11.json`
- `F:\idp-data\results\donut_inference_2026-12-11.json`
- `F:\idp-data\results\ollama_llama_mistral_2026-12-11.json`
- `F:\Intelligent-Document-Processing\reports\FINAL_BILAN_AI_DS_11_12_2026.md`
- `F:\Intelligent-Document-Processing\reports\CHECKLIST_AI_DS_10_12_2026.md` (section 2026-12-11 ajoutée en fin de fichier)

`backend/`, `frontend/`, Celery, n8n, PostgreSQL et MongoDB n’ont pas été modifiés.
