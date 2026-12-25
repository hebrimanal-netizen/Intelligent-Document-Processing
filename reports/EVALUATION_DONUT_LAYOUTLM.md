# Évaluation Donut et LayoutLM — 20 décembre 2026

`executed` true n’est pas une preuve de qualité. Donut quatre catégories et LayoutLM 12/12 n’ont pas été relancés. Aucun fine-tuning.

## Donut

Poids : `F:\Intelligent-Document-Processing\models\huggingface\naver-clova-ix-donut-base`, `pytorch_model.bin` 809 168 699 octets. Inférence CPU déjà faite : `results\donut_four_categories_2026-12-20.json`.

| Catégorie | executed | Exact après espaces | CER normalisé | WER normalisé |
| --- | --- | --- | ---: | ---: |
| invoice | true | oui | 0.0 | 0.0 |
| contract | true | oui | 0.0 | 0.0 |
| form | true | oui | 0.0 | 0.0 |
| administrative | true | oui | 0.0 | 0.0 |

Donut a recopié le texte. Il n’a pas produit les champs du schéma.

Intégration pipeline, 16:55 : `analyze_document` peut lancer `generate_donut_page` si LayoutLM n’a pas tourné, si une image de page est présente, et si la RAM libre est au moins 5 500 Mo. Le Python projet n’a pas `transformers`. Le generate passe alors par `F:\idp-envs\dl\Scripts\python.exe` et `ai_engine\document_ai\donut_generate_cli.py`. Le texte Donut ne remplace pas EasyOCR. À 16:57:28, RAM 2 679,52 Mo : Donut non chargé. Aucun nouveau texte Donut n’a été produit dans cette passe.

Documents supplémentaires non relancés : RAM sous 5 500 Mo.

## LayoutLM

Checkpoint : `F:\Intelligent-Document-Processing\models\huggingface\microsoft-layoutlm-base-uncased`. `pytorch_model.bin` 453 093 832 octets. Tête de classification absente.

Inférence réelle déjà prouvée le 12/12 : `results\layoutlm_inference_2026-12-12.json`, `hidden_state_shape` `[1, 3, 768]`, `logits_shape` null. Aucun logit n’a été fabriqué. Aucune tête n’a été ajoutée : quatre fixtures synthétiques, pas de dataset étiqueté suffisant, RAM insuffisante.

LayoutLM n’est pas déclaré classifieur.
