# Bilan IA — 18 décembre 2026

Racine : `F:\Intelligent-Document-Processing`. Défaut inchangé : EasyOCR anglais et `qwen2.5:1.5b`. Aucun fichier source, modèle, dataset ou preuve n’a été supprimé. L’original Qwen dans `C:\Users\info\.ollama\models` est toujours là (blob principal 986 048 512 octets). Le fichier d’échange Windows n’a pas été modifié. `backend/`, `frontend/`, Celery, n8n, PostgreSQL et MongoDB n’ont pas été touchés.

## Mesures, séparées

RAM, `Win32_OperatingSystem.FreePhysicalMemory`, avant chaque décision de modèle :

- Avant Llama : 2 427 364 Ko, soit 2 370,5 Mo.
- Avant Donut : 2 364 616 Ko, soit 2 309,2 Mo.
- Avant Mistral : 2 372 852 Ko, soit 2 317,2 Mo.

F: libre après la bascule : 21 017 784 320 octets. La réserve de 10 Go (10 737 418 240 octets) est tenue. Le disque aurait encore permis un fichier de 1,3 Go, d’environ 809 Mo ou de 4,4 Go. Ces essais n’ont pas été faits à cause de la RAM, pas à cause du disque.

## Ollama

Copie déjà présente. Pas de nouvelle copie. SHA256 identiques :

- Manifeste `qwen2.5:1.5b` : `65EC06548149B04C096A120E4A6DA9D4017EA809C91734EA5631E89F96DDC57B` (857 octets, C: et F:).
- Blob principal : `183715C435899236895DA3869489CC30AC241476B4971A20285B1A462818A5B4` (986 048 512 octets, C: et F:).

Variable utilisateur `OLLAMA_MODELS=F:\idp-models\ollama`. Seul `ollama.exe` a été arrêté puis relancé. Le processus qui écoute `127.0.0.1:11434` a cette variable. Le journal de démarrage indique `OLLAMA_MODELS:F:\idp-models\ollama` et `total unused blobs removed: 0`.

`ollama list` :

```text
qwen2.5:1.5b    65ec06548149    986 MB
```

Dossier réel des modèles : `F:\idp-models\ollama`. Pas de `ollama pull`.

## Modèles

| Modèle | Cette session | Cause |
| --- | --- | --- |
| Qwen `qwen2.5:1.5b` | déjà testé auparavant, listé, non relancé | Défaut. Copie F: vérifiée. Original C: conservé. |
| LayoutLM | non relancé | `F:\idp-data\results\layoutlm_inference_2026-12-12.json` lu : `executed` true, 1 332 octets, 2026-12-12 19:38:32. Fichier non réécrit. Poids `pytorch_model.bin` 453 093 832 octets. |
| Llama `llama3.2:1b` | non lancé | RAM 2 370,5 Mo, sous 4 000 Mo. Pas de pull. Pas de JSON du 18 décembre. |
| Donut | non lancé | RAM 2 309,2 Mo, sous 5 500 Mo. Poids absents : `F:\idp-models\huggingface\naver-clova-ix-donut-base`. Pas de téléchargement. Pas de JSON du 18 décembre. |
| Mistral `mistral:7b` | non lancé | RAM 2 317,2 Mo, sous 8 000 Mo. Pas de pull. Pas de JSON du 18 décembre. |
| PaddleOCR, EasyOCR, Tesseract | non relancés | Preuves antérieures conservées. |
| FUNSD | non rescoré | CER 0.5569094704946305, WER 0.7694541964481126. |

## Code et tests

Les chemins du code F: visent déjà EasyOCR `F:\idp-models\easyocr`, Paddle `F:\idp-models\paddleocr`, LayoutLM `F:\idp-models\huggingface\microsoft-layoutlm-base-uncased`, Donut prévu `F:\idp-models\huggingface\naver-clova-ix-donut-base`, Tesseract `F:\Tesseract-OCR\tesseract.exe`, Hugging Face `F:\idp-models\huggingface`, `PIP_CACHE_DIR` `F:\pip-cache`, `TEMP` `F:\Temp`, venv `F:\idp-envs\dl` et `F:\idp-envs\paddle`. Aucun chemin de cache vers `C:\Users\info\.cache` ou `C:\Users\info\.paddleocr` n’a été trouvé dans `ai_engine`. Aucun fichier de code modifié. Aucune dépendance installée. Les 53 tests du 16 décembre n’ont pas été relancés.
