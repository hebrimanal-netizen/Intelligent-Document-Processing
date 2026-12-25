# Finalisation IDP — 23 décembre 2026

Projet : `C:\Users\info\Intelligent-Document-Processing`

Le rapport complet des tests réellement exécutés est dans `D:\IDP-Backup\livraison\RAPPORT_TESTS_REELS_2026-12-23.md`.
L'inventaire et les limitations sont dans `D:\IDP-Backup\livraison\INVENTAIRE_ET_LIMITATIONS_2026-12-23.md`.

Sauvegarde vérifiée : `D:\IDP-Backup` (`MANIFEST.txt`, `VERIFICATION.txt`, SHA256 indépendant `ok=6932 bad=0 missing=0`).

Correctifs de cette session :
- pipeline OCR/Qwen isolé dans un processus enfant ;
- temporaires de test vers `D:\IDP-Backup\tmp` ;
- HTTP 415 JSON conservé, message déjà utilisable.

Lancement : `powershell -ExecutionPolicy Bypass -File C:\Users\info\Intelligent-Document-Processing\start-idp.ps1`
