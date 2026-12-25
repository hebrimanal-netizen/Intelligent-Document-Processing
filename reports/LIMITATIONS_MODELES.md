# Limitations des modèles — 20 décembre 2026

Limites observées. Aucune métrique nouvelle inventée.

## Matériel

- Torch CPU. CUDA false.
- RAM libre : 2 134,75 Mo à 16:47:53 ; 1 019,53 Mo plus tard ; 2 302,59 Mo à 16:55:15 ; 2 679,52 Mo à 16:57:28. Sous 8 000 Mo.
- F: libre à 16:57:28 : 14 936 637 440 octets. Réserve de 10 Go tenue.

## OCR

- EasyOCR défaut. Contrat synthétique : dernière ligne réordonnée. Formulaire : point final lu `_`.
- Tesseract 16:57 : facture PNG, CER/WER normalisés 0.0, CER brut 0.09615384615384616 à cause des sauts de ligne.
- Python projet : `paddleocr` et `transformers` absents. PaddleOCR : `F:\idp-envs\paddle`. Donut/LayoutLM : `F:\idp-envs\dl`.
- FUNSD 50 : CER moyen 0.5569094704946305. Autre jeu.

## LLM

- Qwen défaut. Llama sélectionnable, pas le défaut.
- Mistral non installé. `ollama list` = `llama3.2:1b`, `qwen2.5:1.5b`. Preuve `results\mistral_install_blocked_2026-12-20_1656.json`.
- Pas de comparaison Qwen/Llama à conditions identiques dans cette passe.

## Extraction

- Score historique 21/23 exact, quatre fixtures.
- Après récupération OCR : 21/23 exact, 23/23 jetons. Gold non réécrit.
- Pas de gold réel à quatre catégories.

## Donut et LayoutLM

- Donut : recopie de texte sur quatre fixtures déjà prouvée. Generate pipeline branché, non exécuté ici, RAM sous 5 500 Mo.
- LayoutLM : encodeur sans tête. Pas de logits.

## YAKE

- Version 0.7.1, `F:\idp-envs\yake`.
- Texte vide : liste vide. Texte court `FAC-001` : rien d’inventé.
