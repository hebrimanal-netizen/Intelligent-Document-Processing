# Rapport de reprise IDP — 23 décembre 2026, 17h-18h

Projet de travail : `C:\Users\info\Intelligent-Document-Processing`
Originaux F: lus uniquement. Aucune écriture sur F:. F: n'est pas réparé.

## Disque F:

- Disk 1 Realtek RTL9210B-CG : `IsReadOnly = True`
- Volume F: NTFS, `Warning` / `Full Repair Needed`, `fsutil dirty query` = volume non intègre, `fsutil fsinfo volumeinfo` = lecture seule
- Partition F: `IsReadOnly = False` : le verrou est au niveau disque
- Contrôles non encore listés comme déjà faits : BitLocker non associé (accès manage-bde refusé sans élévation), Controlled Folder Access = 0, clés `DeviceInstall\Restrictions` absentes, `Control\Storage` sans WriteProtect
- Reconnexion PnP Realtek non tentée : le volume NTFS est dirty / Full Repair Needed ; un remontage peut écrire le journal
- Copie supplémentaire vers C: non faite : C: n'avait que ~0,2 Go libres au début de cette reprise

## Copie

Aucune nouvelle copie depuis F:. Le backend C: était déjà aligné sur F: (0 fichier manquant, 0 fichier F: plus récent). Les modèles restent lus depuis F:.

## Services vérifiés

- PostgreSQL : `postgres.exe -D C:\Users\info\Intelligent-Document-Processing\var\pgdata`, port 5432. Original `F:\PostgreSQL\data` non démarré, non réinitialisé.
- FastAPI : `http://127.0.0.1:8000`, health ok
- React : `http://127.0.0.1:5173`, proxy `/api-proxy/api/health` = 200
- Ollama : `qwen2.5:1.5b` uniquement. Mistral non rechargé.

## Tests réellement exécutés dans cette reprise

- pytest synthétique : 18 passed (`test_file_security`, `test_workflow`, `test_api_documents`, `test_field_corrections`)
- pytest `test_real_pipeline.py::test_real_invoice_pdf` : crash `Windows fatal exception: access violation` dans torch/EasyOCR (processus pytest séparé)
- Pipeline live FastAPI : document `ad69c071-b974-4924-ab4d-eab630716904`, EasyOCR 8 lignes, `invoice`, Qwen, `due_date` manquant, `pending_review`, ~293 s
- PATCH `due_date=2026-12-20` puis relecture : original `null`, valeur corrigée persistée
- Upload `.json` : HTTP 415
- Navigateur : Dashboard, Documents, fiche facture corrigée, refus `unknown` sur `82092117.png`, Paramètres

## Hors exécution

- n8n, Celery, Redis : absents
- MongoDB : `mongod.exe` absent
- LayoutLM / Donut : RAM insuffisante, `executed: false`
