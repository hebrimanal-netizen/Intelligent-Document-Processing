# Bilan restant — partie IA

Date du contrôle : 2026-12-09. Ce fichier ne modifie aucun code. Aucun téléchargement, aucune installation, aucun `ollama pull` et aucune nouvelle expérience OCR ou LLM n’ont été lancés pour l’écrire.

`reports/PLAN_FINALISATION_AI_DS.md` est antérieur à l’installation de Tesseract. Sa phrase « le binaire Tesseract est absent » et sa recommandation d’installer Tesseract sont périmées. L’état actuel de Tesseract est celui de `reports/CDC_CONFORMITE.md` (section « Tesseract — 2026-12-08 ») et de `tests/ai/tesseract_ocr_compare.json`. Une ligne plus haut dans le même tableau de conformité dit encore que Tesseract n’a pas lu : cette ligne est dépassée par la section datée.

Le critère d’acceptation « analyser les documents par deep learning » n’est pas rempli. LayoutLM et Donut n’ont pas été exécutés. La partie IA n’est pas proche de la finalisation.

Statuts utilisés, et seulement ceux-ci : Terminé et testé, Partiellement terminé, Non implémenté, Non testé, Bloqué en attente d'autorisation.

## 1. Tableau détaillé

| Tâche | Exigence du CDC | État actuel | Preuve réelle | Travail restant |
| --- | --- | --- | --- | --- |
| Préparation des données et prétraitement | Lire des PDF et des images, puis les préparer pour l’OCR | Partiellement terminé | Le pipeline rend les PDF (11 pages sur le cahier des charges). `tests/ai/test_preprocessing.py` fait partie du lot unitaire enregistré (47 passed, non relancé ici). FUNSD : 149 images d’entraînement, 50 de test, 20 noms de validation non déplacés | Le score officiel FUNSD est sur les pixels d’origine. Flou, CLAHE et redressement ont dégradé un essai de 5 images et n’ont pas été retenus. Pas de nouveau réglage |
| EasyOCR | OCR, technologie à conserver | Partiellement terminé | Moteur par défaut anglais. Facture ACME dans `tests/ai/real_invoice_default_qwen.json`. FUNSD 50 images : CER 0.5569094704946305, WER 0.7694541964481126 (`tests/ai/funsd_test50_original_pixels.json`). Comparaison sur deux fixtures : `tests/ai/tesseract_ocr_compare.json` | Le français n’est pas prêt pour la production. Le passage `fr` de la note générée n’est pas une validation générale |
| Tesseract | OCR, technologie à conserver | Partiellement terminé | v5.5.3.20260724 installé dans `F:\Tesseract-OCR`, langues `eng`, `fra`, `osd`. Exécuté sur deux fixtures du projet, comparé à EasyOCR. Détail en section 3 | Pas branché dans `process_document`. PATH global inchangé. Défaut du pipeline : EasyOCR anglais. Ce n’est pas une validation OCR générale |
| PaddleOCR | OCR, technologie à conserver | Bloqué en attente d'autorisation | Interface seulement : `unavailable`, `executed: false`. Aucun texte Paddle. Wheel mesuré : `paddlepaddle-3.3.1-cp311-cp311-win_amd64.whl`, 104 785 835 octets, non installé | Accord explicite avant tout téléchargement. Le wheel dépasse 50 Mo. Dépendances totales non mesurées. RAM actuelle insuffisante pour le lancer sans nouveau contrôle |
| LayoutLM | Analyse deep learning, technologie à conserver | Bloqué en attente d'autorisation | `executed: false`, `document_analysis.status` = `not_run`. Poids mesurés : `pytorch_model.bin` 453 093 832 octets, fichier absent. `transformers` absent. Torch enregistré ailleurs : `2.13.0+cpu`, `cuda = None`, non remesuré ici | Accord, puis téléchargement. Le critère d’analyse deep learning reste ouvert. La RAM libre mesurée maintenant est de 1007 Mo |
| Donut | Analyse deep learning, technologie à conserver | Bloqué en attente d'autorisation | Aucun passage. Poids mesurés : `pytorch_model.bin` 809 168 699 octets, fichier absent | Même blocage que LayoutLM, fichier encore plus lourd |
| Quatre catégories | Facture, contrat, formulaire, document administratif. Pas de cinquième | Partiellement terminé | Facture ACME : `invoice`. Fixtures générées contrat, formulaire et administratif : types conservés dans les JSON `*_after_classifier.json`. Cahier des charges réel : type final `unknown` (`tests/ai/real_cdc_classification_after.json`) | Les trois fixtures générées ne sont pas un jeu public. Aucun corpus public de contrats, formulaires ou documents administratifs n’a été scoré |
| Qwen via Ollama local | LLM local, technologie à conserver | Terminé et testé | Défaut `qwen2.5:1.5b`, seule étiquette installée. Facture : `tests/ai/real_invoice_default_qwen.json`. Hôte local `127.0.0.1:11434`. Pas de cloud, pas de `ollama pull` | Une seule étiquette. L’extraction du cahier des charges est vide. Cela ne couvre pas Llama ni Mistral |
| Llama via Ollama local | LLM local, technologie à conserver | Bloqué en attente d'autorisation | Le nom est accepté par le client. Une étiquette absente est refusée sans pull (`tests/ai/test_ollama_model_choice.py`). Aucune génération. Taille non mesurée | Accord et mesure de taille avant tout `ollama pull`. Non exécuté |
| Mistral via Ollama local | LLM local, technologie à conserver | Bloqué en attente d'autorisation | Même refus unitaire. Absent de `ollama list`. Aucune génération. Taille non mesurée | Même blocage que Llama |
| Extraction | Extraire les informations par LLM local | Partiellement terminé | Facture ACME ancrée : ACME SA, FAC-001, 2026-12-05, `due_date` null, 10000, 2000, 12000, EUR. Fixtures générées extraites. Cahier des charges : `extracted_data` vide. Date `2022-01-01` écartée parce qu’absente de l’OCR | Pas d’extraction Llama ni Mistral. Pas de score d’extraction sur FUNSD. Le long document réel n’a aucun champ |
| Structuration et validation JSON | Données structurées, champs absents à null, pas de champ inventé | Partiellement terminé | Schémas, ancrage OCR, `field_evidence`. Tests unitaires d’ancrage enregistrés. JSON facture cité ci-dessus | Pas de sortie LayoutLM ou Donut. La structuration du cahier des charges est un objet vide, statut `partial` |
| Évaluation | Mesurer la lecture, sans inventer de métrique | Partiellement terminé | OCR FUNSD, 50 images officielles de test, pixels d’origine : CER 0.5569094704946305, WER 0.7694541964481126. `full_dataset_computed` false. Aucun score LLM sur FUNSD | Ne pas rescorer. Ne pas remplacer ces deux nombres. Les 149 images d’entraînement ne sont pas scorées |
| Tests unitaires et tests sur documents réels | Preuves exécutées, pas seulement du code | Partiellement terminé | Lots enregistrés, non relancés pour ce bilan : 47 passed (unitaires, y compris indices de classement), 14 passed (choix de modèle Ollama), 7 passed en 409,99 s (fixtures réelles). Facture ACME et cahier des charges : JSON cités | Pas de test Paddle, LayoutLM, Donut, Llama ou Mistral. Les documents générés ne sont pas un jeu public |

## 2. Ce qui manque, tâche par tâche

Chaque bloc incomplet sépare l’exigence du professeur de ce que le professeur n’a pas demandé.

### Prétraitement — Partiellement terminé

Manque : un prétraitement qui améliore la lecture des formulaires réels sans dégrader FUNSD. L’essai avec flou, CLAHE et redressement a empiré cinq images (CER moyen enregistré 0,8428850418068494). Ce réglage n’a pas été appliqué au score officiel.

Pourquoi : le cahier des charges demande de lire les documents. Il ne demande pas un score FUNSD précis, ni de réentraîner l’OCR.

Fichiers : `ai_engine` prétraitement, `tests/ai/test_preprocessing.py`, `tests/ai/funsd_test50_original_pixels.json` (à ne pas réécrire).

Test pour valider : ne pas rescorer les 50 images. Un futur réglage ne serait valide que sur l’entraînement, jamais choisi sur le test. Aucun tel passage n’a été fait.

Matériel : aucun téléchargement. Ce n’est pas la priorité : le critère ouvert est le deep learning.

Hors exigence du professeur : retoucher FUNSD pour faire baisser le CER.

### EasyOCR — Partiellement terminé

Manque : une évaluation française sur un jeu public. Le défaut reste l’anglais. `latin_g2.pth` existe (comparaison déjà enregistrée), ce n’est pas une mise en production.

Pourquoi : EasyOCR est une technologie du cahier des charges. Le français du projet n’est pas une exigence de production déjà démontrée.

Fichiers : pipeline OCR, `tests/ai/funsd_test50_original_pixels.json`, `tests/ai/tesseract_ocr_compare.json`.

Test : le score FUNSD 50 images reste la preuve OCR. Ne pas le remplacer.

Matériel : poids déjà présents. Pas de nouveau téléchargement.

Hors exigence : déclarer le français prêt.

### Tesseract — Partiellement terminé

Manque : l’appel depuis `process_document`, un jeu autre que deux fixtures du projet, et le maintien du défaut EasyOCR anglais. Voir la section 3. Ce n’est pas « non exécuté ».

Pourquoi : Tesseract est une technologie à conserver. Le cahier des charges ne dit pas que deux PDF générés suffisent comme validation OCR.

Fichiers : `F:\Tesseract-OCR\`, `tests/ai/tesseract_ocr_compare.json`, `tests/ai/run_tesseract_ocr_compare.py`. Le pipeline par défaut n’a pas été modifié.

Test déjà fait : facture `sample_invoice.pdf` et note `generated_french_note.pdf`, même rendu, EasyOCR en regard. Test encore absent : FUNSD, cahier des charges, jeu public.

Matériel : déjà installé sur F:. Pas de second installeur.

Hors exigence : changer le PATH global, remplacer EasyOCR par défaut.

### PaddleOCR — Bloqué en attente d'autorisation

Manque : le wheel, l’installation, et tout texte produit par Paddle.

Pourquoi : le cahier des charges cite PaddleOCR parmi les technologies. Une interface qui répond `unavailable` n’est pas une lecture.

Fichiers : couche OCR qui signale `executed: false`. Aucun JSON de texte Paddle.

Test nécessaire : au moins un document déjà connu (facture ACME) après installation, sans changer le moteur par défaut, puis seulement ensuite un jeu plus large. Rien de cela n’est lancé.

Matériel : 104 785 835 octets pour le wheel seul. Dépendances non mesurées. RAM libre maintenant : 1007 Mo. Disque F: peut stocker le fichier ; l’exécution n’est pas démontrée tenable.

Hors exigence : installer Paddle « pour compléter la liste » sans accord et sans texte produit.

### LayoutLM — Bloqué en attente d'autorisation

Manque : `transformers`, le fichier de poids, et une analyse réelle (`executed: true` avec une sortie).

Pourquoi : le critère d’acceptation est d’analyser par deep learning. LayoutLM est nommé. L’inspection `not_run` ne satisfait pas ce critère.

Fichiers : `reports/deep_learning_report.md` (mesures déjà écrites). Poids absent. Pas de JSON d’analyse LayoutLM.

Test nécessaire : un passage sur un document déjà lu (facture ou une image FUNSD), avec la sortie enregistrée. Pas de score inventé avant ce passage.

Matériel : 453 093 832 octets. Torch CPU enregistré, GPU non remesuré. 1007 Mo de RAM libre ne permettent pas de charger ce modèle. Accord requis, et plus de RAM libre avant tout essai.

Hors exigence : fine-tuning, nouveau jeu, ou un modèle de remplacement.

### Donut — Bloqué en attente d'autorisation

Manque : les mêmes éléments que LayoutLM. Poids 809 168 699 octets, absents. Aucune exécution.

Pourquoi : Donut est le second modèle d’analyse nommé. Les deux sont exigés ; un seul ne fermerait pas le critère, et aucun des deux n’a tourné.

Fichiers : même rapport deep learning. Aucun JSON Donut.

Test et matériel : identiques à LayoutLM, avec un fichier plus lourd. Encore moins tenable sur 1007 Mo libres.

Hors exigence : enchaîner Donut avant d’avoir assez de RAM pour LayoutLM.

### Quatre catégories — Partiellement terminé

Manque : une preuve sur des archives publiques de contrats, formulaires et documents administratifs. Le cahier des charges réel, qui cite des factures au pluriel, sort `unknown`. Le libellé brut du dernier passage est `contract` (`tests/ai/real_cdc_classification_after.json`). Un passage antérieur avait le libellé brut `invoice` ; le type final avait déjà été `unknown`. Le type final n’est pas forcé à `administrative`.

Pourquoi : le périmètre officiel est facture, contrat, formulaire, document administratif. Pas de cinquième catégorie. Une fixture générée montre que le code sait garder ces quatre étiquettes ; elle ne montre pas que le système classe des documents réels variés.

Fichiers : `tests/ai/real_invoice_default_qwen.json`, `tests/ai/real_generated_contract_after_classifier.json`, `tests/ai/real_generated_form_after_classifier.json`, `tests/ai/real_generated_administrative_after_classifier.json`, `tests/ai/real_cdc_classification_after.json`.

Test : ne pas ajouter de catégorie. Ne pas réécrire les anciens JSON qui disent encore `invoice` pour le cahier des charges.

Matériel : Qwen déjà là. Pas de nouveau modèle.

Hors exigence : forcer le cahier des charges en `administrative`, ou créer une cinquième classe.

### Llama et Mistral — Bloqué en attente d'autorisation

Manque : l’installation et toute génération. Le code sait nommer ces familles et refuser une étiquette absente. Ce refus est testé. Ce n’est pas une extraction.

Pourquoi : le cahier des charges demande Llama, Qwen et Mistral via Ollama local. Un seul modèle exécuté ne couvre pas les trois.

Fichiers : `ai_engine/llm/ollama_client.py`, `tests/ai/test_ollama_model_choice.py`. Aucun JSON Llama ou Mistral.

Test nécessaire : après un `ollama pull` autorisé, la même facture ACME, champs comparés à l’OCR, sans changer le défaut `qwen2.5:1.5b`.

Matériel : tailles non mesurées. Aucun catalogue distant consulté pour ce bilan. 1007 Mo libres rendent un grand modèle CPU risqué. Pas de pull ici.

Hors exigence : un modèle cloud, ou une autre famille que Qwen, Llama et Mistral.

### Extraction, JSON, évaluation, tests — Partiellement terminé

Manque : une extraction non vide et ancrée sur un long document réel ; une sortie JSON issue de LayoutLM ou Donut ; un score LLM sur FUNSD ; des tests des moteurs non installés.

Pourquoi : le cahier des charges enchaîne lecture, analyse deep learning, extraction LLM locale et données structurées. L’ancrage « ne pas inventer » est testé et tient sur la facture. Le critère d’analyse n’a aucune sortie à structurer.

Fichiers : `tests/ai/real_invoice_default_qwen.json` (champs ACME complets), `tests/ai/real_cdc_classification_after.json` (`extracted_data` vide, statut `partial`), `tests/ai/funsd_test50_original_pixels.json`.

Test : ne pas rescorer FUNSD. Ne pas remplir le cahier des charges avec des champs absents de l’OCR.

Matériel : Qwen et EasyOCR seulement. Le reste est bloqué.

Hors exigence : un tableau de bord, une métrique LLM inventée, ou un nouveau jeu généré présenté comme jeu public.

## 3. Tesseract : ce qui a réellement tourné

Tesseract 5.5.3 est installé. Ce n’est plus un composant absent.

| Élément | Fait |
| --- | --- |
| Version | `tesseract v5.5.3.20260724`, leptonica 1.87.0 |
| Binaire | `F:\Tesseract-OCR\tesseract.exe`, 1 867 784 octets |
| Installeur | `F:\idp-installers\tesseract-ocr-w64-setup-5.5.3.20260724.exe`, 26 573 224 octets |
| Langues | `eng.traineddata` 4 113 088 octets, `fra.traineddata` 1 130 365 octets, plus `osd` |
| PATH | Global non modifié. `tesseract_cmd` fixé seulement dans le processus de test |
| Défaut du pipeline | EasyOCR anglais, inchangé |

Deux fixtures du projet, mêmes rendus, comparaison dans `tests/ai/tesseract_ocr_compare.json` :

- Facture anglaise `tests/ai/fixtures/sample_invoice.pdf`, Tesseract `eng` et EasyOCR `en` : INVOICE, Supplier ACME SA, Invoice number FAC-001, Invoice date 2026-12-05, Total before tax 10000, Tax amount 2000, Total including tax 12000, Currency EUR. Les espaces diffèrent.
- Note française `tests/ai/fixtures/generated_french_note.pdf`, Tesseract `fra` et EasyOCR `fr` : PROJECT-GENERATED FIXTURE, NOT A PUBLIC DATASET, NOTE FRANÇAISE, Client Société Générale, Date 2026-12-07, Montant 1234,50 EUR, Objet réception du matériel déjà livré.

Ce n’est pas une validation OCR générale. Le cahier des charges n’a pas été relu pour cet essai. FUNSD n’a pas été relu avec Tesseract. Le fichier de la note dit lui-même que ce n’est pas un jeu public.

## 4. FUNSD

Les 50 images officielles de test restent la preuve d’évaluation OCR. Pixels d’origine, sans flou médian, sans CLAHE, sans redressement. Fichier non recalculé ici : `tests/ai/funsd_test50_original_pixels.json`.

- CER moyenne : 0.5569094704946305
- WER moyenne : 0.7694541964481126
- `full_dataset_computed` : false

Aucun score d’extraction LLM n’existe sur FUNSD. LayoutLM n’a pas lu ces images. Les fixtures générées ne remplacent pas ce jeu et ne sont pas un jeu public.

## 5. Français

Le français n’est pas prêt pour la production. Le pipeline par défaut reste EasyOCR anglais. Les lectures `fra` et `fr` portent sur une note générée par le projet, pas sur un corpus français public. Cette comparaison ne change pas cet état.

## 6. Composants lourds non exécutés

| Composant | Octets mesurés | Installé | Exécuté |
| --- | --- | --- | --- |
| PaddleOCR, wheel `paddlepaddle-3.3.1-cp311-cp311-win_amd64.whl` | 104 785 835 | Non | Non |
| LayoutLM `pytorch_model.bin` | 453 093 832 | Non, fichier absent, `transformers` absent | Non |
| Donut `pytorch_model.bin` | 809 168 699 | Non, fichier absent | Non |
| Llama | Non mesuré | Non | Non |
| Mistral | Non mesuré | Non | Non |
| Qwen `qwen2.5:1.5b` | Déjà présent, taille non redemandée | Oui, seule étiquette | Oui |

Llama et Mistral sont des noms sélectionnables. Une étiquette absente est refusée sans `ollama pull`. Seul `qwen2.5:1.5b` a généré du texte.

## 7. Périmètre des coéquipiers

Cette section n’est pas une liste de tâches restantes de la partie IA. Ces éléments n’ont pas été implémentés ici et ne doivent pas être modifiés par la partie IA.

| Sujet | Où il se situe |
| --- | --- |
| FastAPI | Application, `backend/` non modifié par cette partie |
| PostgreSQL | Équipe données, aucune écriture |
| MongoDB | Équipe données, aucune écriture |
| Frontend Streamlit ou React | `frontend/` non modifié |
| Celery | Automation, non lancé ici |
| n8n | Automation, non lancé ici |
| Intégration plateforme | Équipe application, exemple FastAPI du README IA non branché |

## 8. Priorités restantes, partie IA seulement

Contrôle matériel de cette session, lecture seule, sans installation. L’ancienne RAM libre d’environ 2169 Mo, écrite dans `PLAN_FINALISATION_AI_DS.md`, est périmée : elle était plus haute. Mesure actuelle :

| Ressource | Mesure |
| --- | --- |
| C: | 15 789 408 256 octets libres sur 247 857 147 904 |
| D: | 354 308 096 octets libres sur 7 282 356 224 |
| F: | 47 984 508 928 octets libres sur 255 387 680 768 |
| RAM libre | 1007 Mo |
| RAM totale | 16024 Mo |

D: ne peut pas recevoir de modèle. F: peut stocker les fichiers déjà mesurés. 1007 Mo libres ne permettent pas de charger LayoutLM, Donut, ni un grand LLM. Le GPU n’a pas été remesuré. Aucune durée n’est estimée : les preuves ne donnent pas d’heures.

| Priorité | Tâche | Difficulté | Ressources | Matériel actuel |
| --- | --- | --- | --- | --- |
| 1 | Ne pas lancer LayoutLM ni Donut tant que la RAM libre reste autour de 1 Go et tant qu’il n’y a pas d’accord | Le critère ouvert est bloqué par le matériel et par l’autorisation | Poids 453 093 832 et 809 168 699 octets, `transformers` absent | Ne peut pas le faire maintenant |
| 2 | Obtenir un accord, mesurer à nouveau la RAM, puis seulement envisager LayoutLM | Élevée. CPU seulement d’après l’ancien rapport torch, GPU non revu | F: pour le fichier, RAM bien au-dessus de 1007 Mo | Bloqué |
| 3 | Donut après LayoutLM, même conditions, fichier plus lourd | Élevée | 809 168 699 octets | Bloqué |
| 4 | PaddleOCR seulement après accord | Moyenne à élevée. Dépendances non mesurées | Wheel 104 785 835 octets | Stockage F: possible. Exécution non tenue pour acquise sur 1007 Mo |
| 5 | Llama puis Mistral, tailles d’abord, pull seulement après accord, défaut Qwen conservé | Inconnue tant que la taille n’est pas mesurée | Non mesuré | Non. 1007 Mo libres sont trop bas pour un grand modèle |
| 6 | Garder Tesseract hors du défaut. Ne pas réinstaller. Un branchement optionnel dans le pipeline ne fermerait pas le critère deep learning | Faible, et insuffisant pour l’acceptation | Déjà installé | Possible plus tard, sans téléchargement. Ce n’est pas la prochaine exigence |
| 7 | Ne pas rescorer FUNSD. Ne pas ajouter de catégorie. Ne pas déclarer le français prêt | Nulle si on n’y touche pas | Aucune | Déjà l’état correct |

Durée de chaque ligne : non estimé.

## 9. Réponses explicites

### Qu'est-ce qui est réellement terminé ?

EasyOCR anglais a lu la facture ACME, les fixtures générées, 11 pages du cahier des charges et les 50 images FUNSD de test. Qwen `qwen2.5:1.5b` a classé et extrait la facture ACME avec les champs ancrés (ACME SA, FAC-001, 2026-12-05, échéance nulle, 10000, 2000, 12000, EUR). Les valeurs absentes de l’OCR restent nulles. Tesseract 5.5.3 a lu deux fixtures du projet, pas un jeu d’évaluation. Quatre catégories existent dans le code et tiennent sur des fixtures générées. Cela ne ferme pas le cahier des charges.

### Qu'est-ce qui reste obligatoire ?

L’analyse deep learning par LayoutLM et par Donut. PaddleOCR, qui n’a produit aucun texte. Llama et Mistral, qui n’ont pas été exécutés. Une évaluation qui ne présente pas deux fixtures générées comme un jeu public. Le français de production n’est pas une case cochée. Le score FUNSD reste celui déjà écrit ; il n’a pas à être refait pour « finir ».

### Qu'est-ce qui est bloqué ?

PaddleOCR, LayoutLM, Donut, Llama et Mistral. Chacun attend une autorisation de téléchargement. Les poids LayoutLM et Donut et le wheel Paddle dépassent 50 Mo. Les tailles Llama et Mistral ne sont pas mesurées. La RAM libre mesurée pour ce bilan est de 1007 Mo sur 16024 Mo : même avec un accord, ces modèles ne doivent pas être lancés dans cet état.

### Quelle est la prochaine tâche ?

Aucune exécution immédiate. La prochaine exigence du professeur est l’analyse LayoutLM, puis Donut. Elle ne commence pas tant qu’il n’y a pas d’accord et tant que la RAM libre n’est pas revue à la hausse. Brancher Tesseract, déjà exécuté hors pipeline, ne remplace pas cette analyse. Ne pas télécharger en attendant.

### La partie est-elle proche de la finalisation ?

Non. Le critère d’analyse deep learning n’est pas rempli. Deux des trois OCR du cahier des charges ne sont pas dans le pipeline par défaut, et l’un d’eux n’a jamais produit de texte. Deux des trois LLM n’ont jamais généré. L’évaluation OCR publique est un CER d’environ 0,56 et un WER d’environ 0,77 sur 50 formulaires, sans score LLM. Le document réel le plus long sort `unknown` et sans champs. La partie IA est loin d’être finalisée.
