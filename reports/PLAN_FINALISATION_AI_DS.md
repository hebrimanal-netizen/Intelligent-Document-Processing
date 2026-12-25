# Plan de finalisation — partie IA

Date du contrôle : 2026-12-08. Ce fichier ne modifie aucun code. Aucun téléchargement, aucune installation et aucun arrêt de processus n’ont été faits pour l’écrire.

Une classe Python ou une interface qui répond `unavailable` / `not_run` / `executed: false` n’est pas une exécution. Les statuts utilisés sont : Terminé et testé, Partiellement terminé, Non implémenté, Non testé.

Les workflows, PostgreSQL, MongoDB, FastAPI, Streamlit et React sont le périmètre de l’équipe. Ils n’ont pas été modifiés. Ils restent Non implémenté de ce côté.

## 1. État réel de chaque exigence

| Exigence | Statut | Code présent | Technologie installée | Exécutée | Résultat testé | Travail restant |
| --- | --- | --- | --- | --- | --- | --- |
| OCR EasyOCR | Partiellement terminé | Oui, pipeline par défaut | Oui, poids anglais et `latin_g2.pth` | Oui, anglais sur la facture, les fixtures, FUNSD et le cahier des charges | Oui pour l’anglais. Le français a une comparaison enregistrée, pas un statut de production | Garder l’anglais par défaut. Ne pas déclarer le français prêt |
| PaddleOCR | Non implémenté | Interface seule | Non | Non | Non | Accord avant tout wheel |
| Tesseract | Non implémenté | Interface seule. `pytesseract` indiqué installé dans `reports/ocr_report.md` | Binaire absent | Non | Non. Aucun texte Tesseract | Mesurer l’installeur, puis accord |
| LayoutLM | Non implémenté | Fonctions d’inspection, `local_files_only` | Poids absents. `transformers` absent | Non | Non | Accord. Poids 453 093 832 octets |
| Donut | Non implémenté | Fonctions d’inspection | Poids absents. `transformers` absent | Non | Non | Accord. Poids 809 168 699 octets |
| Qwen via Ollama | Terminé et testé | Oui | Oui, seule étiquette `qwen2.5:1.5b` | Oui | Oui, facture ACME et fixtures générées | Aucune autre étiquette Qwen installée |
| Llama | Non testé | Le nom est accepté par le client local | Non. Absent de `ollama list` | Non | Le refus d’une étiquette absente est testé. Aucune génération | Accord et mesure de taille avant `ollama pull` |
| Mistral | Non testé | Le nom est accepté par le client local | Non. Absent de `ollama list` | Non | Même test de refus. Aucune génération | Accord et mesure de taille avant `ollama pull` |
| Quatre catégories | Partiellement terminé | `invoice`, `contract`, `form`, `administrative`. Pas de cinquième catégorie | Non applicable | Oui sur des PDF générés par le projet | Oui pour ces fixtures. Ce n’est pas une validation sur un jeu public | Ne pas ajouter de catégorie |
| Prétraitement | Partiellement terminé | Oui | Non applicable | Oui pour le rendu PDF du pipeline | Tests unitaires enregistrés. Le score FUNSD officiel n’utilise pas ce prétraitement | Ne pas retoucher FUNSD pour améliorer le score |
| Structuration et validation | Partiellement terminé | Oui, schémas et ancrage OCR | Non applicable | Oui | Champs hors OCR à `null`. Facture ACME ancrée | La qualité sur un long document reste faible |
| LLM uniquement local | Partiellement terminé | Oui. Hôte non local refusé | Ollama local, un seul modèle | Oui pour Qwen | Oui | Llama et Mistral non installés |
| Ne pas inventer de champs | Terminé et testé | Oui | Non applicable | Oui | Valeurs gardées seulement si elles sont dans l’OCR | À conserver |
| FUNSD | Partiellement terminé | Chargeur et score OCR | Jeu présent | OCR EasyOCR des 50 images de test, pixels d’origine | CER et WER ci-dessous. Pas de score LLM. Entraînement non scoré | Ne pas rescorer. Ne pas déplacer les images |
| Lire | Partiellement terminé | EasyOCR exécuté. Paddle et Tesseract non | EasyOCR seulement | EasyOCR seulement | Facture, fixtures, FUNSD, cahier des charges | Deux moteurs OCR manquants |
| Analyser (deep learning) | Non implémenté | Interfaces LayoutLM et Donut | Non | Non | Non | Accord pour les poids |
| Extraire (LLM local) | Partiellement terminé | Qwen, et noms Llama / Mistral | Qwen seulement | Qwen seulement | Facture et fixtures. Cahier des charges sans champs | Llama et Mistral non exécutés |
| Structurer | Partiellement terminé | JSON par schéma, `field_evidence` | Non applicable | Oui | Facture ancrée. Cahier des charges : `extracted_data` vide | Pas de structuration LayoutLM ou Donut |
| Workflows | Non implémenté | Hors de cette partie | Non vérifié ici | Non par cette partie | Non | Équipe automation. Ne pas modifier `automation/` |
| PostgreSQL et MongoDB | Non implémenté | Hors de cette partie | Non vérifié ici | Non par cette partie | Non | Équipe données. Ne pas modifier les bases |
| FastAPI, Streamlit ou React | Non implémenté | Exemple non branché dans le README IA | Non vérifié ici | Non par cette partie | Non | Équipe application. Ne pas modifier `backend/` ni `frontend/` |

## 2. Preuves

Ces chiffres ne sont pas recalculés ici.

- FUNSD, 50 images officielles de test, pixels d’origine : CER 0.5569094704946305, WER 0.7694541964481126. Fichier : `tests/ai/funsd_test50_original_pixels.json`.
- LLM par défaut `qwen2.5:1.5b` exécuté sur la facture ACME. Fichier récent : `tests/ai/real_invoice_default_qwen.json`. Type `invoice`, fournisseur ACME SA, numéro FAC-001, date 2026-12-05, `due_date` null, montants 10000, 2000 et 12000, devise EUR.
- Les fixtures générées ne sont pas une validation sur un jeu public. Fichiers : `tests/ai/real_generated_contract_after_classifier.json`, `tests/ai/real_generated_form_after_classifier.json`, `tests/ai/real_generated_administrative_after_classifier.json`.
- Le français n’est pas prêt pour la production. Le défaut du pipeline reste l’anglais.
- LayoutLM et Donut n’ont pas été exécutés. Poids mesurés : 453 093 832 et 809 168 699 octets. `transformers` n’est pas installé. Torch enregistré : `2.13.0+cpu`, `cuda = None` (`reports/deep_learning_report.md`). Le GPU n’a pas été remesuré dans cette session.
- PaddleOCR n’est pas installé. Le wheel a été mesuré à 104 785 835 octets et n’a pas été installé.
- Le binaire Tesseract est absent. Le paquet `pytesseract` est indiqué installé. Aucun texte OCR Tesseract n’a été produit (`reports/ocr_report.md`).
- Llama et Mistral sont des noms sélectionnables en local, mais ils ne sont pas installés et n’ont pas été exécutés. Une étiquette absente est refusée sans `ollama pull`. Seul `qwen2.5:1.5b` est installé. Test : `tests/ai/test_ollama_model_choice.py`, résumé enregistré **14 passed, 1 warning, 0.98s** avec `tests/ai/test_classification_cues.py` (`reports/AI_TEST_REPORT.md`).
- Cahier des charges : type final `unknown`. Libellé brut du modèle : `contract`, dans `tests/ai/real_cdc_classification_after.json`. Un passage antérieur avait le libellé brut `invoice` (`reports/CLASSIFICATION_DIAGNOSIS.md`, source `tests/ai/real_cdc_not_invoice.json`).
- Quatre catégories officielles seulement : `invoice`, `contract`, `form`, `administrative`. Aucune cinquième catégorie.
- Workflows, PostgreSQL, MongoDB, FastAPI, Streamlit et React : périmètre de l’équipe, fichiers non modifiés par cette partie.

## 3. Contraintes matérielles mesurées maintenant

Commande en lecture seule, sans installation.

| Ressource | Mesure |
| --- | --- |
| Disque C: | 8,33 Go libres sur 230,83 Go |
| Disque D: | 0,33 Go libres sur 6,78 Go |
| Disque F: | 45,78 Go libres sur 237,85 Go |
| RAM libre | 2169 Mo |
| RAM totale | 16024 Mo |
| Python | 3.11.9, 64 bits |

Le disque D: ne peut pas recevoir de modèle. Le disque C: a peu de marge. Les poids, s’ils sont un jour autorisés, doivent viser F:. 2169 Mo de RAM libre rendent un grand modèle CPU risqué. Le contrôle GPU de `reports/deep_learning_report.md` n’a pas été refait ici.

## 4. Plan priorisé

1. Ne rien télécharger. Garder le socle déjà testé : EasyOCR anglais, Qwen `qwen2.5:1.5b`, quatre catégories, ancrage des champs, score FUNSD des 50 images.
2. Ne pas ajouter de catégorie. Ne pas rescorer FUNSD. Ne pas déclarer le français prêt.
3. Laisser workflows, bases, FastAPI et interfaces à l’équipe.
4. Avant tout installateur : accord explicite, taille mesurée, disque F: seulement, et nouveau contrôle de RAM.
5. Premier candidat après accord : binaire Tesseract, parce que `pytesseract` est déjà là et qu’aucun texte de ce moteur n’existe. Sa taille n’est pas mesurée : ne pas le lancer tant que la taille n’est pas connue.
6. Ensuite, seulement après accord : PaddleOCR. Le wheel seul fait 104 785 835 octets. Les dépendances totales ne sont pas mesurées.
7. Ensuite, seulement après accord et avec plus de RAM libre : LayoutLM (453 093 832 octets) puis Donut (809 168 699 octets). `transformers` manque. Torch est CPU.
8. Llama et Mistral en dernier. Ils ne sont pas installés, leur taille n’est pas mesurée, et 2169 Mo libres ne suffisent pas à lancer un grand modèle.

## 5. Installations qui exigent un accord avant tout téléchargement

Aucune de ces installations n’est lancée.

| Technologie | Taille estimée | Disque total avec dépendances | Dépendances en plus | Risques | Raison CDC |
| --- | --- | --- | --- | --- | --- |
| PaddleOCR | Wheel mesuré : 104 785 835 octets | Non mesuré | Non mesuré au-delà du wheel | Python 3.11.9, CPU seulement, pas de NVIDIA revérifié ici. Wheel déjà au-dessus de 50 Mo. RAM libre 2169 Mo | Moteur de lecture prévu, aujourd’hui non exécuté |
| Binaire Tesseract | Non mesuré | Non mesuré | `pytesseract` déjà indiqué installé. Le binaire manque | Python 3.11.9, CPU, pas de NVIDIA. La taille peut dépasser 50 Mo : non vérifié | Moteur de lecture prévu, aucun texte produit |
| LayoutLM | 453 093 832 octets pour `pytorch_model.bin` | Non mesuré | `transformers` absent. Torch `2.13.0+cpu` déjà là | CPU seulement. 2169 Mo libres sont justes pour un transformer. Pas de NVIDIA revérifié | Analyse deep learning, aujourd’hui non exécutée |
| Donut | 809 168 699 octets pour `pytorch_model.bin` | Non mesuré | `transformers` absent | Plus lourd que LayoutLM. CPU seulement. RAM libre actuelle insuffisante pour le lancer sereinement | Analyse deep learning, aujourd’hui non exécutée |
| Llama | Non mesuré | Non mesuré | Ollama local déjà présent. L’étiquette n’est pas installée | Un `ollama pull` peut faire plusieurs gigaoctets : non mesuré. 2169 Mo libres ne permettent pas un grand modèle | LLM local prévu, non exécuté |
| Mistral | Non mesuré | Non mesuré | Ollama local déjà présent. L’étiquette n’est pas installée | Même limite que Llama. Taille non mesurée | LLM local prévu, non exécuté |

## 6. Blocages techniques

- PaddleOCR, Tesseract, LayoutLM et Donut n’ont pas tourné. Les critères « lire » et « analyser » ne sont pas remplis.
- `transformers` n’est pas installé. Les poids LayoutLM et Donut sont absents et au-dessus de 50 Mo.
- Seul `qwen2.5:1.5b` est installé. Llama et Mistral sont refusés tant qu’ils ne sont pas dans `ollama list`, et aucun pull n’est autorisé sans accord.
- RAM libre mesurée : 2169 Mo. Disque D: : 0,33 Go libres. Disque C: : 8,33 Go libres.
- Le français n’est pas un motif pour changer le lecteur par défaut.
- Le cahier des charges sort `unknown` après un libellé brut `contract`. Ce n’est pas une facture. Les quatre catégories officielles ne comprennent pas une cinquième classe « cahier des charges ».
- Les fixtures générées ne prouvent pas un jeu public.
- Workflows et bases ne peuvent pas être comptés comme faits ici.

## 7. Recommandation

La prochaine étape utile exige un accord. Il s’agit du binaire Tesseract : mesurer d’abord la taille de l’installeur, ne pas le télécharger dans cette étape, et ne l’installer que si l’accord couvre la taille réelle. C’est le trou OCR le plus étroit, parce que le paquet Python est déjà indiqué présent et qu’aucun texte Tesseract n’existe.

Ne pas commencer par LayoutLM, Donut, PaddleOCR, Llama ou Mistral. Leurs tailles connues dépassent 50 Mo, ou bien leur taille n’a pas été mesurée, et 2169 Mo de RAM libre ne justifient pas un grand modèle maintenant.

Aucun téléchargement n’est lancé par ce rapport.
