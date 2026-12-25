# Livraison finale IA et Data Science — 20 décembre 2026

Racine : `F:\Intelligent-Document-Processing`. Mesure de clôture : 16:57:28, RAM 2 679,52 Mo, F: 14 936 637 440 octets libres.

## Tâches terminées

- Audit stockage F: : modèles 3 719 845 011 octets, Ollama projet 2 307 173 195 octets, junction `environments` → `F:\idp-envs`. Aucun fichier supprimé.
- Deux erreurs d’extraction identifiées : contrat `important_information` = `thirty days notice:` ; formulaire `important_information` = `null`.
- Récupération `important_information` depuis les lignes OCR restantes.
- Sélecteur OCR : EasyOCR défaut, Tesseract et PaddleOCR en override, moteur inconnu refusé.
- Donut generate branché dans `analyze_document`, sans remplacer EasyOCR.
- Tesseract exécuté sur `sample_invoice_rendered.png`.
- Tests légers : 102 passed, 0 failed.
- Rapports mis à jour.

## Corrections

- `ai_engine/cleaning/validation_service.py` : récupération OCR de `important_information`.
- `ai_engine/llm/prompts.py` : phrase complète demandée.
- `ai_engine/pipeline.py` : validation du moteur OCR.
- `ai_engine/document_ai/donut_engine.py`, `donut_generate_cli.py`, `document_ai_service.py` : generate Donut gardé par la RAM.

## Modèles installés sur F:

EasyOCR, PaddleOCR, Tesseract, LayoutLM base, Donut base, Qwen 2.5 1.5B, Llama 3.2 1B, YAKE 0.7.1. Mistral 7B absent.

## Modèles réellement intégrés

Dans `process_document` : EasyOCR, Qwen, YAKE, grounding. Overrides : Tesseract, PaddleOCR. Donut generate branché, non exécuté ici. LayoutLM inspecté. Llama sélectionnable, pas le défaut. Mistral non intégré.

## Tests

102 passed, 0 failed, 27,36 s. `results\pytest_light_2026-12-20_mission.json`. Tests lourds non relancés.

## Évaluations

- OCR historique : Tesseract CER 0.0024242424242424242, EasyOCR 0.04324012392463468, PaddleOCR 0.01588784808999625. Non réécrit.
- Tesseract 16:57 facture PNG : CER/WER normalisés 0.0.
- Classification stockée : 4/4.
- Extraction historique : 21/23 exact.
- Extraction après récupération, Qwen non rappelé : 21/23 exact, 23/23 jetons. `results\extraction_recovery_2026-12-20.json`.
- Donut quatre fixtures : CER/WER normalisés 0.0, preuve antérieure.
- LayoutLM : encodeur, pas de logits.

## Chemins

- Projet : `F:\Intelligent-Document-Processing`
- Ollama : `models\ollama`
- Hugging Face : `models\huggingface`
- YAKE / venvs : `F:\idp-envs`
- Temporaires : `F:\Temp`

## Preuves

- `results\extraction_recovery_2026-12-20.json`
- `results\tesseract_invoice_png_2026-12-20.json`
- `results\pytest_light_2026-12-20_mission.json`
- `results\mistral_install_blocked_2026-12-20_1656.json`
- preuves historiques Qwen, Donut, OCR, YAKE, LayoutLM non réécrites

## Bloqué

- Mistral 7B : RAM 2 679,52 Mo < 8 000 Mo. Aucun pull. Aucun substitut.
- Relance EasyOCR, PaddleOCR, Donut, LayoutLM, Qwen, Llama : RAM sous les seuils du code, sauf Tesseract.
- Fine-tuning LayoutLM : tête absente, quatre fixtures, RAM insuffisante.
- Scores réels quatre catégories : gold réel absent.

## Conformité CDC

Exigences vérifiées, note 1 = vérifié, 0.5 = partiel, 0 = absent.

| Exigence | Note | Motif |
| --- | ---: | --- |
| OCR | 1 | EasyOCR défaut, Tesseract exécuté, Paddle override |
| Deep Learning | 0.5 | Donut et LayoutLM installés et déjà exécutés ; LayoutLM sans tête |
| Analyse documentaire | 0.5 | inspection pipeline ; Donut generate branché, non exécuté ici |
| Classification quatre catégories | 0.5 | 4/4 synthétique ; pas de gold réel |
| Extraction intelligente | 0.75 | 21/23 exact historique ; 23/23 jetons après récupération |
| LLM local | 0.75 | Qwen intégré ; Llama séparé ; Mistral absent |
| JSON | 1 | schémas et preuves |
| Mots-clés | 1 | YAKE FR/EN/vide |
| Documents inconnus | 1 | `unknown` |
| Informations absentes | 1 | `null` |
| Tests et évaluation | 0.75 | 102 tests légers ; lourds non relancés |

Somme 8.75 / 11 = 79.5 %.

Obligatoire CDC : OCR, classification, extraction, LLM local, JSON, mots-clés, `unknown`, `null`, tests. Donut, LayoutLM classifieur, Mistral et fine-tuning restent expérimentaux ou bloqués.

La mission n’est pas à 100 % : Mistral n’a produit aucune sortie.
