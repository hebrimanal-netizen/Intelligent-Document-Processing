# Avancement IA

Date : 2026-12-07. Ce fichier s’ajoute aux rapports déjà présents. Il ne les remplace pas.

## Fait et testé

- Pipeline `process_document(file_path, document_type=None)` : OCR anglais EasyOCR, puis Qwen `qwen2.5:1.5b`, puis champs ancrés dans le texte OCR.
- Quatre schémas : facture, contrat, formulaire, administratif. Relancés ce jour. Facture fixture : ACME SA, FAC-001, 2026-12-05, due_date null, 10000, 2000, 12000, EUR, statut `partial`.
- Contrat, formulaire et administratif générés : types corrects, statut `partial`, champs ancrés. Détail : `reports/AI_TEST_REPORT.md`.
- FUNSD chargé depuis `datasets/forms/funsd` : 149 images d’entraînement, 50 de test, pas de validation, pas de fuite. Contrôle : `tests/ai/funsd_validation_stats.json`.
- CER/WER EasyOCR anglais sur les pixels d’origine pour les 50 images officielles de test : CER 0.5569094704946305, WER 0.7694541964481126. Fichier `tests/ai/funsd_test50_original_pixels.json`. Les scores des 5 et des 15 images n’ont pas été réécrits. Diagnostic : `reports/FUNSD_OCR_DIAGNOSIS.md`.
- Une facture n’est gardée que si le texte OCR contient le mot entier `invoice` ou `facture`. Sinon le type de sortie devient `unknown` et les champs facture ne sont pas renvoyés. Le bloc `classification` garde la réponse du modèle.
- Une liste de validation de 20 documents pris seulement dans l’entraînement : `datasets/forms/funsd/validation_from_training.json`. Le test officiel n’a pas été touché.
- Langue OCR : `AI_OCR_LANG=en|fr`, défaut `en`. Le français charge `latin_g2` sans retirer `english_g2.pth`.
- Les documents de plusieurs pages sont extraits par pages, puis fusionnés : une valeur n’est gardée que si les morceaux non nuls sont d’accord. Sinon le champ reste null et le conflit est noté. Plafond : 12 morceaux, délai Ollama 180 secondes par appel.
- Latin EasyOCR : `F:\idp-models\easyocr\latin_g2.pth`, 15 406 141 octets, MD5 `469869130aad1a34e8f9086f4262bc59`, identique à `easyocr/config.py`. Le zip de 14 284 936 octets est à côté. `english_g2.pth` n’a pas été supprimé. Aucun nouveau téléchargement.
- Note française générée, lue avec les accents, la date et le montant : `tests/ai/latin_sample_ocr.json`.
- Plafond de pages : valeur omise = 11 ; valeur invalide ou nulle = le défaut 11, jamais un nombre illimité de pages. Un PDF de 3 pages avec limite 2 n’en rend que 2.
- OCR vide et facture sans champ ancré ont des messages distincts. Les champs manquants restent null.

## Partiel

- Cahier des charges : la comparaison anglais / latin déjà enregistrée sur 11 pages (`tests/ai/cdc_ocr_english.txt`, `tests/ai/cdc_ocr_french_latin.txt`) n’a pas été relancée. Le pipeline par défaut reste anglais. Un appel avec découpage par page est dans `tests/ai/real_cdc_chunked.json` : 11 pages, 11 morceaux LLM, statut `partial`, type `invoice`. `supplier` et `invoice_number` valent `Intelligent Document Processing`, texte présent à partir de la page 2 et absent de la page 1, donc une valeur de page ultérieure a été gardée. `currency` vaut `EUR`, lu seulement sur la page 1. La date `2022-01-01` proposée au morceau 3 a été écartée parce qu’elle n’est pas dans l’OCR. L’ancien JSON de 5 pages et `tests/ai/real_cdc_11pages.json` n’ont pas été réécrits.
- Relecture du même PDF après la règle d’évidence, fichier nouveau `tests/ai/real_cdc_not_invoice.json` : 11 pages, statut `partial`, classification du modèle encore `invoice`, type de sortie `unknown`, `extracted_data` `{}`. Aucun champ facture n’est présenté. La date `2022-01-01` reste écartée. Le titre présent dès la page 2 n’est plus renvoyé comme fournisseur ni comme numéro. Les JSON précédents du cahier des charges n’ont pas été réécrits. Le français n’a pas été relancé et n’est pas prêt pour la production.
- Diagnostic puis nouveau classifieur : `reports/CLASSIFICATION_DIAGNOSIS.md`. Relance `tests/ai/real_cdc_classification_after.json` : le modèle a répondu `{"document_type": "contract"}`, la décision finale est `unknown`, `extracted_data` est `{}`. Le type administratif n’a pas été forcé. Les anciens JSON du cahier des charges n’ont pas été réécrits. FUNSD n’a pas été rescoré. La note française synthétique n’a pas été relancée.
- Contrats, documents administratifs et factures réelles externes manquent. Les fixtures générées et FUNSD ne les remplacent pas. FUNSD est un jeu de formulaires. Le cahier des charges est un document externe, pas une facture.
- FUNSD `process_document` sur deux images de test seulement. Les scores LLM du jeu complet n’existent pas.
- Le statut reste `partial` tant que LayoutLM et Donut ne tournent pas, même si l’OCR et le LLM réussissent.

## Non fait

- LayoutLM et Donut : pas de poids, `transformers` absent, pas de passage avant. Non opérationnels.
- PaddleOCR : non installé, non exécuté. Wheel Windows cp311 mesuré à 104 785 835 octets.
- Tesseract : binaire absent.
- SROIE, CORD, RVL-CDIP, CUAD : non téléchargés. FUNSD ne couvre ni les factures ni les contrats.
- Score LLM sur les 50 images de test FUNSD, et score OCR sur les 149 d’entraînement : non calculés. Le score OCR des 50 images de test est dans la section Fait.
