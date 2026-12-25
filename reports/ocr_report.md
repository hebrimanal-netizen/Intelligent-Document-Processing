# Rapport OCR

Le pipeline par défaut reste EasyOCR en anglais. PaddleOCR et Tesseract n’ont pas produit de texte.

## EasyOCR anglais

Les poids `craft_mlt_25k.pth` et `english_g2.pth` sont dans `F:\idp-models\easyocr`. Ils ont servi pour la facture fixture, les cinq images FUNSD et le cahier des charges. GPU désactivé.

## Français / latin

Avant téléchargement, un HEAD sur https://github.com/JaidedAI/EasyOCR/releases/download/v1.3/latin_g2.zip a renvoyé `Content-Length` 14 284 936 octets (sous 50 Mo). Le zip a été enregistré dans `F:\idp-models\easyocr\latin_g2.zip`, puis `latin_g2.pth` (15 406 141 octets). MD5 du `.pth` : `469869130aad1a34e8f9086f4262bc59`, identique à la somme publiée dans la config EasyOCR pour `latin_g2`. Le code de langue `fr` charge ce fichier, pas un modèle `french_g2` séparé.

Comparaison réelle sur `C:\Users\info\Desktop\NLP\cahier des charge nlp.pdf`, fichier non modifié (SHA-256 `956a61d5e20a4ae8b7a230a75b7c22f038c268e92b92f03505913b5e6ee140f2` avant et après). Onze pages rendues pour chaque langue. Le lecteur latin a été ouvert avec `download_enabled=False`.

| Langue | Pages | Caractères | Octets du fichier | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| en | 11 | 14 051 | 14 692 | `2357DE5F179D73C8F1DAF0F26589D0E99EF4C34D410937058B65901A9B49049A` |
| fr (latin_g2) | 11 | 14 051 | 14 836 | `34738210F6FBECDB9E90E0F48F32D836AAC38A32B70D56C9AFCADF28034BFDF5` |

Les deux textes n’ont pas le même contenu. Exemple en tête de page 1 : l’anglais lit `declenchement` et `reterence` ; le latin lit `déclenchement` et `référence`. La page 2 a 36 lignes en anglais et 35 en latin. Il n’y a pas de transcription de référence, donc pas de CER sur ce PDF. Le pipeline par défaut n’a pas été basculé en français : `process_document` sur ce fichier utilise encore l’anglais (`tests/ai/real_cdc_11pages.json`, 14 051 caractères, 11 pages).

## PaddleOCR

Non installé, non exécuté. Nouveau contrôle PyPI de `paddlepaddle` 3.3.1 : le wheel `paddlepaddle-3.3.1-cp311-cp311-win_amd64.whl` fait 104 785 835 octets. Aucun `pip install` n’a été lancé. Aucune comparaison Paddle n’existe.

## Tesseract

`where.exe tesseract` ne trouve pas le binaire. Absents aussi : `C:\Program Files\Tesseract-OCR\tesseract.exe`, le dossier Program Files (x86), et `%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe`. Le moteur reste indisponible. Le paquet Python `pytesseract` est installé, le binaire ne l’est pas. Aucun texte Tesseract n’a été produit.

## Pages et troncature

`AI_MAX_PAGES` vaut maintenant 11. Le nouvel appel sur le cahier des charges a donc rendu 11 pages. Le prompt LLM reste coupé à 4 000 caractères. `extracted_text` garde les 14 051 caractères OCR. Les erreurs enregistrées disent que le texte a été tronqué avant la classification et avant l’appel LLM. L’ancien fichier `tests/ai/real_cdc.json` (5 pages, type invoice) n’a pas été réécrit.
