# Plan d’exécution — stockage F: et suite IA

Date du contrôle : 2026-12-09. Lecture seule. Aucun code Python, aucun JSON de résultats, aucun `PLAN_RAPIDE_AI_DS.md` et aucun `CDC_CONFORMITE.md` n’ont été modifiés. Aucune variable d’environnement, aucun PATH, aucune config globale. Aucun dossier créé. Aucun fichier déplacé ni supprimé. Aucun processus arrêté. Aucun `pip install`, aucun `ollama pull`, aucun téléchargement HTTP de corps de fichier, aucun modèle lancé.

Les chiffres déjà écrits restent la référence. FUNSD 50 images n’est pas rescoré : CER 0.5569094704946305, WER 0.7694541964481126, fichier `tests/ai/funsd_test50_original_pixels.json` (présent, non relu pour un nouveau score). Défaut du pipeline inchangé : EasyOCR anglais + `qwen2.5:1.5b`. Quatre catégories seulement : invoice, contract, form, administrative. LLM local seulement.

## 1. Mesures de cette session

`Get-CimInstance Win32_OperatingSystem` et `Win32_LogicalDisk`.

| Ressource | Valeur brute | Lecture |
| --- | --- | --- |
| FreePhysicalMemory | 1 834 784 Ko | 1 878 818 816 octets, soit 1 792 Mo (1 834 784 / 1 024) |
| TotalVisibleMemorySize | 16 408 876 Ko | 16 802 689 024 octets, soit 16 024 Mo |
| C: libre | 10 928 046 080 octets | sur 247 857 147 904 |
| D: libre | 354 308 096 octets | sur 7 282 356 224. Disque trop petit pour une installation |
| F: libre | 47 984 058 368 octets | sur 255 387 680 768 |

Le plan du 2026-12-09 (`reports/PLAN_RAPIDE_AI_DS.md`) avait 1 643 Mo libres et 47 984 508 928 octets libres sur F:. Cette session est à 1 792 Mo et 47 984 058 368 octets sur F:. L’écart disque est de 450 560 octets. L’écart RAM est de 149 Mo. C’est le même ordre de grandeur : environ 1,8 Go libres sur 16 Go.

Le code refuse déjà un transformer quand la RAM libre passe sous 1,5 Gio (`LOW_RAM_BYTES` = 1 610 612 736 octets dans `ai_engine/system_probe.py`). La mesure CIM est 268 206 080 octets au-dessus de ce seuil (256 Mo). Ce dépassement n’est pas une marge d’inférence mesurée. Aucune étape ne démarre.

`ollama list` a répondu en local, en moins de 8 secondes, sans pull. Une seule étiquette : `qwen2.5:1.5b`, identifiant `65ec06548149`, taille affichée 986 MB. Torch n’a pas été importé. `torch/version.py` du site-packages global contient toujours `__version__ = '2.13.0+cpu'` et `cuda = None`. Torch n’est pas réinstallé.

## 2. Répertoires sur F:

| Chemin | État |
| --- | --- |
| `F:\idp-models` | Présent. Seul enfant : `easyocr` |
| `F:\idp-models\easyocr` | Présent. Fichiers : `craft_mlt_25k.pth` (83 152 330), `english_g2.pth` (15 143 997), `latin_g2.pth` (15 406 141), `latin_g2.zip` (14 284 936) |
| `F:\idp-models\ollama` | Absent |
| `F:\idp-models\huggingface` | Absent |
| `F:\idp-models\layoutlm` | Absent |
| `F:\idp-models\donut` | Absent |
| `F:\idp-models\paddle` | Absent |
| `F:\idp-cache` | Absent |
| `F:\idp-envs` | Absent |
| `F:\idp-venv-dl` et `F:\idp-venv-paddle` | Absents. Noms du plan précédent, non repris ici |
| `F:\idp-data` | Présent |
| `F:\idp-installers` | Présent |
| `F:\idp-backup` | Présent |
| `F:\pip-cache` | Présent |
| `F:\Temp` | Présent |
| `F:\Tesseract-OCR` | Présent, `tesseract.exe` présent |

`F:\idp-models` existe. `F:\idp-cache` et `F:\idp-envs` n’existent pas. Ils ne sont pas créés ici. Il faudra les créer après autorisation, en même temps que `F:\idp-models\ollama`, `F:\idp-models\huggingface`, `F:\idp-models\layoutlm` et `F:\idp-models\donut`.

## 3. Où pointent les caches aujourd’hui

Variables lues dans l’environnement utilisateur, machine et processus. Aucune n’a été écrite.

| Variable | Utilisateur | Machine | Processus | Effet réel |
| --- | --- | --- | --- | --- |
| `EASYOCR_MODEL_DIR` | vide | vide | vide | Le code prend le défaut `F:\idp-models\easyocr` (`ai_engine/config.py`). Les poids sont déjà sur F: |
| `OLLAMA_HOST` | vide | vide | vide | Défaut du code : `http://127.0.0.1:11434` |
| `OLLAMA_MODEL` | vide | vide | vide | Défaut du code : `qwen2.5:1.5b` |
| `OLLAMA_MODELS` | vide | vide | vide | Ollama utilise `C:\Users\info\.ollama\models`. Manifeste présent : `registry.ollama.ai\library\qwen2.5\1.5b`. Binaire : `C:\Users\info\AppData\Local\Programs\Ollama\ollama.exe` |
| `HF_HOME`, `HF_HUB_CACHE`, `HUGGINGFACE_HUB_CACHE`, `TRANSFORMERS_CACHE` | vides | vides | vides | Pas de cache hub. `C:\Users\info\.cache\huggingface` existe et ne contient pas de dossier `hub` (seulement `xet` et un fichier d’agent). Aucun poids LayoutLM ni Donut |
| `TEMP` / `TMP` | `C:\Users\info\AppData\Local\Temp` | `C:\Windows\TEMP` | `C:\Users\info\AppData\Local\Temp` | Les temporaires d’installation iraient sur C: |
| `PIP_CACHE_DIR` | vide | vide | vide | Pip utilise le cache par défaut `C:\Users\info\AppData\Local\pip\Cache` (présent). `F:\pip-cache` existe et n’est pas la variable active |
| `PYTHONPATH` | `F:\PySpark\packages` | vide | `F:\PySpark\packages` | Laissé tel quel. Ce n’est pas un cache du pipeline |

Déjà sur F: : poids EasyOCR, Tesseract, `F:\pip-cache`, `F:\Temp`, `F:\idp-data`, `F:\idp-installers`, `F:\idp-backup`.

Encore sur C: : le code du projet `C:\Users\info\Intelligent-Document-Processing` (aucun venv dans le projet), Python 3.11.9 `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe`, torch `2.13.0+cpu` et EasyOCR dans ce site-packages global, Ollama et le blob Qwen, le cache Hugging Face vide de modèles, TEMP, le cache pip actif, le PDF du CDC `C:\Users\info\Desktop\NLP\cahier des charge nlp.pdf`. `transformers`, `paddleocr`, `paddle` et `sentencepiece` sont absents de ce site-packages. `C:\Users\info\.paddleocr` est absent.

Le code des moteurs :

- EasyOCR lit `settings.easyocr_model_dir`, donc F: tant que la variable reste vide.
- LayoutLM et Donut cherchent d’abord `F:\idp-models\layoutlm` et `F:\idp-models\donut` (`config.json`), puis `%USERPROFILE%\.cache\huggingface\hub`, puis `HF_HOME\hub` (`ai_engine/document_ai/common.py`). Les deux fonctions chargent avec `local_files_only=True`.
- PaddleOCR n’a aucune variable de dossier. L’appel prévu est `PaddleOCR(use_angle_cls=True, lang="en", use_gpu=False, show_log=False)` sans `det_model_dir`. Un premier import écrirait dans `%USERPROFILE%\.paddleocr` sur C:, sauf une modification de code ultérieure et autorisée qui passerait des dossiers sous `F:\idp-models`.
- Le client Ollama ne choisit pas le dossier des blobs. Seule `OLLAMA_MODELS`, lue par le serveur Ollama, le fait.

Variables à régler plus tard, pas maintenant :

- `OLLAMA_MODELS=F:\idp-models\ollama` avant un pull Llama ou Mistral. La régler alors que Qwen est seulement dans `C:\Users\info\.ollama\models` ferait disparaître Qwen de `ollama list`, parce qu’Ollama n’a qu’un dossier de modèles. Aucun blob n’est déplacé dans ce contrôle. Le pull attend une décision explicite sur la coexistence avec Qwen, puis une autorisation séparée.
- `HF_HOME=F:\idp-models\huggingface` pour que le cache du CLI ne tombe pas dans `C:\Users\info\.cache\huggingface`. Les poids que le code reconnaît en premier restent `F:\idp-models\layoutlm` et `F:\idp-models\donut` (`--local-dir`). `F:\idp-cache` est l’autre emplacement possible pour `HF_HOME` ; un seul des deux sera choisi au moment autorisé. Ici le choix décrit est `F:\idp-models\huggingface`.
- `PIP_CACHE_DIR=F:\pip-cache` pour le processus d’installation, afin que les wheels ne remplissent pas `C:\Users\info\AppData\Local\pip\Cache`.
- `TEMP` et `TMP` du processus d’installation vers `F:\Temp`. Le TEMP utilisateur actuel reste sur C: tant qu’il n’est pas changé.
- `EASYOCR_MODEL_DIR`, `OLLAMA_HOST` et `OLLAMA_MODEL` restent tels quels. Le défaut EasyOCR anglais + `qwen2.5:1.5b` ne change pas.

C: n’a que 10 928 046 080 octets libres, déjà autour de 10 Gio. Un LayoutLM de 453 093 832 octets écrit sur C: passerait C: sous 10 Gio. Les pulls Ollama doivent viser F:.

## 4. Réserve de 10 Go sur F:

Réserve demandée : 10 Go encore libres après téléchargement. Ici 1 Go = 1 073 741 824 octets (2^30), comme les « Mo » du plan précédent (Ko / 1 024). Les tailles Ollama « 1,3 Go » et « 4,4 Go » sont les libellés déjà écrits dans `PLAN_RAPIDE_AI_DS.md`, convertis par excès : 1,3 × 2^30 → 1 395 864 372 octets ; 4,4 × 2^30 → 4 724 464 026 octets. Une lecture décimale (10^9) est plus petite et ne change pas la conclusion.

Somme des cinq téléchargements encore nécessaires, tailles du plan précédent, sans nouveau sondage :

| Étape isolée | Taille retenue | F: après ce seul fichier | Reste au-dessus de 10 Gio |
| --- | --- | --- | --- |
| LayoutLM `pytorch_model.bin` | 453 093 832 | 47 530 964 536 | oui, 36 793 546 296 |
| Donut `pytorch_model.bin` | 809 168 699 | 47 174 889 669 | oui, 36 437 471 429 |
| Wheel `paddlepaddle` 2.6.2 | 81 108 282 | 47 902 950 086 | oui, 37 165 531 846 |
| `llama3.2:1b` | 1 395 864 372 | 46 588 193 996 | oui, 35 850 775 756 |
| `mistral:7b` | 4 724 464 026 | 43 259 594 342 | oui, 32 522 176 102 |

Somme des cinq : 7 463 699 211 octets. F: après les cinq : 40 520 359 157 octets, soit 29 782 940 917 octets au-dessus de la réserve de 10 Gio. Tout télécharger d’un coup ne casserait pas la réserve de 10 Go sur F:, ni en binaire ni en décimal (reste alors 40 940 687 555 octets). C’est quand même interdit : une technologie à la fois, RAM insuffisante, closure `pip` non résolue, et risque d’écrire sur C: si les variables ne sont pas posées avant.

Wheels déjà chiffrés en plus, hors des cinq lignes : `transformers` 4.46.3 (10 034 536), `tokenizers` 0.20.3 (2 381 616), `huggingface-hub` 0.26.5 (447 766), `safetensors` 0.4.5 (285 973), `sentencepiece` 0.2.3 (1 653 925), `paddleocr` 2.8.1 (407 546). Total 15 211 362 octets. Les archives d’inférence déjà notées (`en_PP-OCRv4_rec_infer.tar` 10 240 000, `en_PP-OCRv3_det_infer.tar` 4 003 840, `en_PP-OCRv3_rec_infer.tar` 9 963 520) ajoutent 24 207 360 octets, avec une taille de premier import encore non mesurée et une URL de détection v4 déjà en 404. Ces compléments ne rapprochent pas F: de la réserve. Le total résolu par un solveur `pip` n’existe pas : ce contrôle n’en a pas lancé.

## 5. Premier pas unique

LayoutLM d’abord. Les poids font 453 093 832 octets, le critère deep learning du CDC est bloquant, et Llama `llama3.2:1b` pèse 1,3 Go pour un client déjà en place qui ne débloque pas ce critère.

Comparaison sur la RAM actuelle (1 878 818 816 octets libres) :

- LayoutLM : le fichier tient dans la RAM libre et laisserait 1 425 724 984 octets. L’inférence CPU n’a jamais été mesurée sur cette machine. 256 Mo au-dessus du seuil code de 1,5 Gio ne sont pas une marge d’exécution.
- Llama 1B : le fichier laisserait 482 954 444 octets. Le fichier publié occupe déjà presque toute la RAM libre, avant cache de contexte et avant Qwen s’il est encore chargé.
- Mistral 7B : 4 724 464 026 octets, supérieur à la RAM libre. Chargement impossible sur cette mesure.
- Donut : 809 168 699 octets, reste théorique 1 069 650 117 octets, inférence non mesurée.

Aucune de ces marges n’est suffisante. Aucune étape ne démarre.

Premier pas proposé, et le seul à autoriser ensuite :

- nom : LayoutLM `microsoft/layoutlm-base-uncased`
- taille : 453 093 832 octets
- chemin : `F:\idp-models\layoutlm`, venv `F:\idp-envs\dl`, cache `HF_HOME=F:\idp-models\huggingface`
- RAM : inférence non mesurée ; libre actuelle 1 792 Mo ; lancement refusé sur cette mesure
- non lancé, en attente d’un oui

Un oui sur la mesure actuelle ne déclenche pas le téléchargement. L’utilisateur libère la RAM lui-même et une nouvelle mesure est faite avant toute commande. Aucun processus n’est tué depuis ce plan. Les étapes suivantes attendent chacune une autorisation séparée.

## 6. Ordre

Une technologie à la fois. Pas de téléchargement groupé. Le processus de l’étape en cours se termine avant la suivante. Pour Ollama, le déchargement prévu plus tard est `ollama stop` et `keep_alive` à 0 : ce n’est pas fait maintenant. Le plan précédent mettait Llama 1B en premier parce qu’il était le plus léger côté client déjà installé. Ce plan le place après le critère CDC.

1. LayoutLM. Premier pas. Non lancé, en attente d’un oui. Refusé tant que la RAM reste dans cette bande.
2. Donut, même venv, après la fin du processus LayoutLM.
3. PaddleOCR, autre venv.
4. Llama `llama3.2:1b`.
5. Mistral `mistral:7b`.
6. Évaluation des quatre catégories sur les documents déjà présents.
7. Tests et preuve, sans nouvelle métrique inventée et sans rescore FUNSD.

Qwen reste installé et reste le défaut. Il doit être déchargé de la mémoire avant une étape lourde, parce que le plan précédent retient qu’un modèle Ollama reste chargé environ 5 minutes. Ce déchargement n’est pas exécuté ici.

## 7. LayoutLM

Méthode la plus légère, à décrire seulement. Après autorisation et après une RAM remesurée : créer `F:\idp-envs` et `F:\idp-models\huggingface`, puis un venv `F:\idp-envs\dl` avec le Python `C:\Users\info\AppData\Local\Programs\Python\Python311\python.exe` et `--system-site-packages`, pour voir le torch `2.13.0+cpu` déjà installé sans le réinstaller. Un venv sans ce drapeau ne verrait pas torch. Poser pour ce processus seulement `HF_HOME=F:\idp-models\huggingface`, `PIP_CACHE_DIR=F:\pip-cache`, `TEMP=F:\Temp`, `TMP=F:\Temp`. Installer `transformers==4.46.3`, avec `tokenizers==0.20.3`, `huggingface-hub==0.26.5`, `safetensors==0.4.5`. Puis `huggingface-cli download microsoft/layoutlm-base-uncased --local-dir F:\idp-models\layoutlm`. Pas de `transformers` 5.x : la 5.27.0 du plan précédent exige `kernels` et, dans l’extra torch, `torch>=2.6`, et un hub 2.x sort de la contrainte `<1.0` de la 4.46.3.

RAM : non mesurée pour une inférence CPU de ce checkpoint. Fichier 453 093 832 octets contre 1 878 818 816 octets libres. Lancement refusé.

Disque : F: après ce fichier 47 530 964 536 octets, au-dessus de la réserve. Les quatre wheels cités ajoutent environ 13 Mo. Le closure complet n’est pas sommé.

Dépendances : filelock, numpy, packaging, pyyaml, regex, requests, tqdm, souvent déjà présentes. Pas de `sentencepiece` pour ce LayoutLM de base. Torch déjà là.

Durée : estimation, pas une mesure. Environnement, wheels et poids : de l’ordre d’une à deux heures. Premier passage CPU : non mesuré, lent sur CPU.

Risques : Windows, Python 3.11.9, CPU seulement, pas de GPU NVIDIA. Mélanger 4.46 et un hub 2.x casse l’installation. `--system-site-packages` expose aussi les autres paquets globaux. Ne pas lancer en même temps que Qwen, Donut ou Paddle. Le défaut OCR et le défaut LLM ne changent pas.

## 8. Donut

Méthode : le même `F:\idp-envs\dl` et le même `HF_HOME`, seulement après la fin du processus LayoutLM. Ajouter `sentencepiece==0.2.3` (1 653 925 octets, compatible cp311). Poids `naver-clova-ix/donut-base` vers `F:\idp-models\donut`. Le plan précédent note que `model.safetensors` a répondu 404 ; le fichier retenu est `pytorch_model.bin`, 809 168 699 octets, absent.

RAM : non mesurée. Le fichier vaut déjà environ 43 % de la RAM libre actuelle (reste théorique 1 069 650 117 octets). Lancement refusé sur 1 792 Mo.

Disque : F: après ce seul fichier 47 174 889 669 octets. La réserve tient. Ne pas le télécharger avec LayoutLM.

Dépendances : la pile 4.46.3, plus `sentencepiece`.

Durée : estimation. Téléchargement plus long que LayoutLM. Passage CPU non mesuré, au moins aussi lourd.

Risques : les mêmes que LayoutLM, fichier plus gros. Donut attend la fin de LayoutLM et sa propre autorisation.

## 9. PaddleOCR

Méthode : un autre venv, `F:\idp-envs\paddle`, créé sans `--system-site-packages`, pour que `numpy<2` et OpenCV restent dans ce venv et ne réécrivent pas le torch global ni le venv LayoutLM. `PIP_CACHE_DIR=F:\pip-cache`, `TEMP=F:\Temp`. Wheel retenu : `paddlepaddle==2.6.2` cp311 Windows, 81 108 282 octets. Paquet `paddleocr` 2.8.1 (407 546 octets), pas la 2.9.1 (albumentations, albucore) et pas la 3.8.0. Le wheel 3.3.1 (104 785 835 octets) n’est pas le couple choisi. Les modèles d’inférence, plus tard, doivent viser un dossier sous `F:\idp-models` ; le code actuel ne le fait pas et enverrait les fichiers dans `C:\Users\info\.paddleocr`. Le moteur par défaut reste EasyOCR. Brancher Paddle sur F: demandera une modification de code autorisée, hors de ce rapport.

RAM : non mesurée. Aucun minimum publié n’a été relevé dans le plan précédent. Avec 1 792 Mo libres, l’essai n’est pas lancé.

Disque : le wheel 2.6.2 laisse 47 902 950 086 octets. La réserve tient. La somme du closure n’est pas mesurée. Ce contrôle n’a pas lancé de solveur.

Dépendances, métadonnées déjà écrites : shapely, scikit-image, imgaug, pyclipper, lmdb, numpy<2, opencv-python, opencv-contrib-python, Pillow, pyyaml, requests. Les wheels OpenCV 5.1.0.95 vus à part (47 965 460 et 59 258 619 octets) et `scikit-image` 0.26.0 (11 878 486) ne sont pas un couple prouvé avec PaddleOCR 2.8. `paddleocr` 3.8.0 tire `paddlex` et `scipy` ; `scipy` 1.18.1 n’a pas de wheel Windows cp311. Raison de rester sur 2.6.2 + 2.8.

Durée : estimation. Installation et premier texte sur la facture déjà connue : de l’ordre d’une à quelques heures si l’import casse. Durée réelle non mesurée.

Risques : Windows, Python 3.11.9, CPU seulement. PaddleOCR 2.8 avec Paddle 3.3.1 n’est pas le couple retenu. PaddleOCR 3.8 avec scipy sans wheel cp311 est un mauvais couple. Ne pas partager ce venv avec transformers. Ne pas changer `AI_OCR_ENGINE`.

## 10. Llama

Méthode : après les trois étapes ci-dessus, chacune terminée et déchargée, et après une décision sur `OLLAMA_MODELS`. Créer `F:\idp-models\ollama`. Tant que cette variable est vide, un `ollama pull` écrirait à côté de Qwen dans `C:\Users\info\.ollama\models`, sur un C: déjà à 10 928 046 080 octets libres. Étiquette `llama3.2:1b`, 1,3 Go publiés. `llama3.2:3b` (2,0 Go dans le plan précédent) n’est pas retenu. Aucune pile Python nouvelle. Le client refuse déjà une étiquette absente de `/api/tags` sans pull.

RAM : non mesurée au-delà de la taille publiée. 1 395 864 372 octets contre 1 878 818 816 libres, reste 482 954 444 octets. Marge insuffisante. Lancement refusé. Qwen, s’il est chargé, réduit encore cette marge.

Disque F: après ce seul modèle : 46 588 193 996 octets. La réserve de 10 Go tient. Le blocage est la RAM, et le dossier Ollama encore sur C:.

Dépendances : Ollama déjà utilisé par Qwen. Pas de cloud.

Durée : estimation. Préparation et un essai sur la facture déjà connue : quelques dizaines de minutes si le téléchargement est fluide. Non mesuré.

Risques : Windows, CPU seulement. Un 1B ne remplace pas LayoutLM. Le défaut reste `qwen2.5:1.5b`. Changer `OLLAMA_MODELS` sans y rendre Qwen visible coupe le défaut. Aucun déplacement de blob dans ce plan.

## 11. Mistral

Méthode : le même `OLLAMA_MODELS` sur F:, en dernier, pull `mistral:7b` (4,4 Go publiés). Pas d’étiquette plus petite retenue dans le plan précédent. Pas de pile Python nouvelle.

RAM : non mesurée. 4 724 464 026 octets dépassent les 1 878 818 816 octets libres. Chargement impossible sur cette mesure. La FAQ citée par le plan précédent ne donne pas un minimum en Go pour ce 7B.

Disque : F: après ce seul fichier 43 259 594 342 octets. La réserve tient. Il ne se télécharge pas avec les étapes précédentes, et seulement après une RAM remesurée.

Durée : estimation. Plus long que Llama à cause des 4,4 Go. L’essai facture n’a de sens qu’après un chargement réussi.

Risques : 16 024 Mo au total, CPU seulement. Un 7B peut rester trop lourd même après fermeture d’applications par l’utilisateur. Pas de cloud. Jamais en parallèle. Qwen reste le défaut.

## 12. Évaluation des quatre catégories

Seulement après qu’une technologie autorisée a réellement tourné, une catégorie de document à la fois. Documents déjà sur le disque, aucun téléchargement SROIE, CORD, RVL-CDIP ou CUAD :

| Catégorie | Fichier déjà présent |
| --- | --- |
| invoice | `tests/ai/fixtures/sample_invoice.pdf` et `tests/ai/fixtures/sample_invoice_rendered.png` |
| contract | `tests/ai/fixtures/generated_contract.pdf` |
| form | `tests/ai/fixtures/generated_form.pdf` |
| administrative | `tests/ai/fixtures/generated_administrative.pdf` |
| texte externe déjà utilisé | `C:\Users\info\Desktop\NLP\cahier des charge nlp.pdf` |

Ces PDF générés ne sont pas un jeu public. FUNSD n’est pas rescoré. Aucune CER, WER ou F1 nouvelle n’est inventée ici. Une exécution ultérieure enregistrera le statut réel (`executed`, texte, erreurs). Le statut `partial` actuel vient du fait que LayoutLM et Donut ne tournent pas : ce n’est pas un score.

## 13. Tests et preuve

La preuve d’aujourd’hui est ce contrôle de chemins et de RAM. Les JSON déjà produits restent en place, dont `tests/ai/funsd_test50_original_pixels.json`. Les tests qui refusent un pull et un hôte non local restent la preuve du client Ollama. Une preuve future, après oui et après RAM suffisante, sera un nouveau fichier de résultat par technologie, écrit seulement à ce moment-là, sur une facture ou une fixture déjà connue, puis l’arrêt du modèle avant le suivant. Ce rapport n’ajoute pas ce fichier.

## 14. Hors de cette suite

FastAPI, frontend, Celery, n8n, PostgreSQL et MongoDB ne sont pas modifiés. Pas de cinquième catégorie. Pas de cloud. Pas de réinstallation de torch. Pas de création de `F:\idp-cache` ni de `F:\idp-envs` dans cette étape.

La partie IA ne se termine pas sur cette mesure de 1 792 Mo. Le disque F: peut accueillir chaque fichier, y compris les cinq d’un coup, sans passer sous 10 Go. La RAM ne peut en charger aucun.
