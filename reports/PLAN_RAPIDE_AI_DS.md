# Plan rapide — partie IA

Date du contrôle : 2026-12-09. Ce fichier ne modifie aucun code, aucune variable d’environnement et aucun PATH. Aucun téléchargement de modèle, aucun `pip install`, aucun `ollama pull` et aucun arrêt de processus n’ont été faits pour l’écrire.

Les résultats déjà écrits restent la référence. Le score FUNSD des 50 images de test n’est pas recalculé et ne doit pas être remplacé : CER 0.5569094704946305, WER 0.7694541964481126, fichier `tests/ai/funsd_test50_original_pixels.json`. EasyOCR anglais, Tesseract 5.5.3 sur deux fixtures (`tests/ai/tesseract_ocr_compare.json`) et Qwen `qwen2.5:1.5b` restent en place. Quatre catégories seulement. LLM local seulement. La partie FastAPI, bases, frontend, Celery et n8n appartient aux coéquipiers.

La partie IA ne peut pas être terminée aujourd’hui. La RAM libre mesurée ci-dessous ne permet pas de lancer la suite.

## 1. Mesure actuelle

Lecture seule, cette session.

| Ressource | Mesure |
| --- | --- |
| RAM libre | 1643 Mo |
| RAM totale | 16024 Mo |
| C: libre | 13 627 060 224 octets sur 247 857 147 904 |
| D: | 354 308 096 octets libres. Disque inutilisable pour les installations |
| F: libre | 47 984 508 928 octets sur 255 387 680 768 |
| Python | 3.11.9 |
| Torch déjà enregistré | `2.13.0+cpu`, CUDA absent. Non réinstallé, non remesuré ici |

Le bilan précédent citait 1007 Mo libres. Cette valeur est périmée. La mesure de cette session est 1643 Mo. C’est encore du même ordre : environ 1,6 Go libres sur 16 Go. F: a la place disque. La RAM n’a pas la marge pour charger un modèle supplémentaire.

Réglages à décrire seulement, sans les appliquer maintenant :

- environnement virtuel : `F:\idp-venv-dl` pour LayoutLM et Donut, `F:\idp-venv-paddle` pour PaddleOCR
- `HF_HOME` : `F:\idp-models\huggingface`
- `OLLAMA_MODELS` : `F:\idp-models\ollama`
- le défaut du pipeline reste EasyOCR anglais et `qwen2.5:1.5b`

## 2. Ce qui est déjà exécuté

| Technologie | État utilisé pour ce plan |
| --- | --- |
| EasyOCR | Exécuté en anglais. Défaut du pipeline |
| Tesseract 5.5.3 | Installé dans `F:\Tesseract-OCR`, `eng` et `fra`. Lu seulement sur deux fixtures du projet. Ce n’est pas une validation OCR générale |
| Qwen `qwen2.5:1.5b` | Installé et testé via Ollama local |
| FUNSD 50 images | CER et WER cités plus haut. Aucun score LLM sur ce jeu |

## 3. Ordre unique, un modèle à la fois

Aucun téléchargement groupé. Chaque modèle se charge, se teste, puis se décharge avant le suivant. Pour Ollama, le déchargement prévu plus tard est `ollama stop` et `keep_alive` à 0. Ce n’est pas un arrêt de processus fait maintenant. Pour LayoutLM, Donut et Paddle, le processus de test doit se terminer avant le modèle suivant.

La suite ne peut pas commencer tant que la RAM libre reste à 1643 Mo. L’utilisateur libère lui-même de la RAM. Aucun processus n’est tué depuis ici.

Quand une nouvelle mesure montrera une marge réelle, l’ordre est :

1. Llama `llama3.2:1b` (plus petit modèle manquant, client Ollama déjà en place)
2. LayoutLM (critère deep learning, poids 453 093 832 octets)
3. Donut (même environnement, poids 809 168 699 octets)
4. PaddleOCR (environnement séparé, dépendances encore non sommées)
5. Mistral `mistral:7b` (4,4 Go publiés, en dernier)

Qwen n’est pas retiré. Il doit être déchargé de la mémoire avant l’étape 1, parce que la FAQ Ollama actuelle indique qu’un modèle reste chargé environ 5 minutes.

## 4. Llama

Méthode la plus légère sur F: : `ollama pull llama3.2:1b` avec `OLLAMA_MODELS` pointé vers `F:\idp-models\ollama`. Étiquette publiée sur `https://ollama.com/library/llama3.2` : `llama3.2:1b`, 1,3 Go. L’étiquette `llama3.2:3b` fait 2,0 Go et n’est pas le premier choix.

RAM pour l’exécuter : non mesuré sur cette machine. La FAQ Ollama consultée décrit un chargement CPU dans la mémoire système, sans donner un minimum en Go pour un modèle 1B. Le fichier publié fait déjà 1,3 Go, et la RAM libre est de 1643 Mo. La marge est trop faible pour le fichier, le cache de contexte et Qwen s’il est encore chargé. L’étape ne démarre pas dans cet état.

Disque F: : 1,3 Go publiés, plus l’espace déjà libre (47 984 508 928 octets). Le disque suffit. La RAM ne suffit pas.

Dépendances supplémentaires : aucune pile Python nouvelle. Ollama est déjà utilisé par Qwen.

Durée : estimation, pas une mesure. Préparation et un essai facture : de l’ordre de quelques dizaines de minutes si le téléchargement est fluide. Durée réelle non mesurée.

Risques : Windows, CPU seulement, pas de GPU. Un modèle 1B ne remplace pas le critère LayoutLM. Le défaut doit rester `qwen2.5:1.5b`. Pas de cloud.

## 5. LayoutLM

Méthode la plus légère sur F: : un environnement `F:\idp-venv-dl`, Python 3.11.9, `HF_HOME=F:\idp-models\huggingface`. Installer la ligne `transformers` 4.46.3, pas la 5.27.0. Wheel mesuré : `transformers-4.46.3-py3-none-any.whl`, 10 034 536 octets. Dépendances directes de cette ligne, wheels mesurés : `tokenizers` 0.20.3, 2 381 616 octets ; `huggingface-hub` 0.26.5, 447 766 octets ; `safetensors` 0.4.5, 285 973 octets. Torch `2.13.0+cpu` est déjà là : ne pas le réinstaller. Poids `microsoft/layoutlm-base-uncased`, `pytorch_model.bin`, 453 093 832 octets, fichier absent.

`transformers` 5.27.0 (wheel 14 023 720 octets) exige `kernels` et, dans l’extra torch, `torch>=2.6`. Ce n’est pas l’installation la plus légère, et `huggingface-hub` 2.6.0 (867 114 octets) sort de la contrainte `<1.0` de transformers 4.46.3. Il ne faut pas mélanger ces versions.

RAM pour l’exécuter : non mesuré. Aucun minimum publié n’a été relevé pour une inférence CPU de ce checkpoint. Les poids seuls font 453 093 832 octets. Avec 1643 Mo libres, l’inférence CPU n’est pas lancée.

Disque F: : les poids 453 093 832 octets plus les wheels cités, de l’ordre de 15 Mo. F: peut les stocker. La somme exacte du closure `pip` n’a pas été calculée par un solveur : les wheels directs ci-dessus sont mesurés, le total résolu ne l’est pas.

Dépendances supplémentaires : filelock, numpy, packaging, pyyaml, regex, requests, tqdm, déjà souvent présents. Pas de `sentencepiece` pour ce LayoutLM de base.

Durée : estimation, pas une mesure. Création de l’environnement, installation et téléchargement des poids : de l’ordre d’une à deux heures. Le premier passage CPU sur une page : durée non mesurée, et lente sur CPU.

Risques : Windows, Python 3.11.9, CPU seulement, `transformers` absent aujourd’hui. Un mauvais mélange 4.46 / hub 2.x casse l’installation. Le GPU n’a pas été revu. Ne pas lancer en même temps que Qwen, Llama ou Paddle.

## 6. Donut

Méthode la plus légère sur F: : le même `F:\idp-venv-dl` et le même `HF_HOME`, après la fin du processus LayoutLM. Poids `naver-clova-ix/donut-base`, `pytorch_model.bin`, 809 168 699 octets, fichier absent. Ajouter `sentencepiece` seulement pour Donut. Wheel mesuré : `sentencepiece` 0.2.3, 1 653 925 octets, compatible cp311.

RAM pour l’exécuter : non mesuré. Les poids seuls font 809 168 699 octets, déjà la moitié environ de la RAM libre actuelle. L’inférence CPU n’est pas lancée sur 1643 Mo.

Disque F: : 809 168 699 octets plus `sentencepiece`. Le disque suffit. Ne pas télécharger Donut en même temps que LayoutLM.

Dépendances supplémentaires : la pile transformers 4.46.3 déjà décrite, plus `sentencepiece`.

Durée : estimation, pas une mesure. Le téléchargement des poids est plus long que LayoutLM. Le passage CPU est non mesuré et au moins aussi lourd.

Risques : mêmes que LayoutLM, avec un fichier plus gros. Donut ne se lance qu’après déchargement de LayoutLM.

## 7. PaddleOCR

Méthode la plus légère sur F: : un autre environnement, `F:\idp-venv-paddle`, pour ne pas casser la pile transformers. Le plus petit wheel `paddlepaddle` cp311 Windows trouvé dans les métadonnées PyPI est `paddlepaddle-2.6.2-cp311-cp311-win_amd64.whl`, 81 108 282 octets. Le wheel déjà connu `paddlepaddle-3.3.1-cp311-cp311-win_amd64.whl` fait 104 785 835 octets. Un en-tête HTTP avec plage d’un octet a confirmé `Content-Range` `0-0/104785835` pour le 3.3.1. Le corps du wheel n’a pas été enregistré.

Le paquet `paddleocr` le plus cohérent avec le wheel 2.6.2 est une 2.x, pas la 3.8.0. Wheel `paddleocr` 2.8.1 : 407 546 octets. La 2.9.1 épingle en plus `albumentations` et `albucore`. La 3.8.0 ne pèse que 147 595 octets mais dépend de `paddlex[ocr-core]`.

RAM pour l’exécuter : non mesuré. Aucun minimum publié n’a été relevé ici. Avec 1643 Mo libres, l’essai n’est pas lancé.

Disque F: : le wheel 2.6.2 tient largement dans les 47 984 508 928 octets libres. La taille totale des dépendances n’est pas mesurée. Ce contrôle n’a pas exécuté de solveur `pip` et n’a pas téléchargé de wheel.

Dépendances supplémentaires, métadonnées seulement :

- `paddleocr` 2.8.1 demande notamment shapely, scikit-image, imgaug, pyclipper, lmdb, numpy<2, opencv-python, opencv-contrib-python, Pillow, pyyaml, requests. La somme de ce closure n’est pas mesurée.
- Wheels récents vus à part, sans les prendre pour un total : `opencv-python` 5.1.0.95, 47 965 460 octets ; `opencv-contrib-python` 5.1.0.95, 59 258 619 octets ; `scikit-image` 0.26.0, 11 878 486 octets. OpenCV 5 n’est pas une version prouvée avec PaddleOCR 2.8.
- `paddleocr` 3.8.0 et `paddlex` 3.8.0 (wheel 2 602 306 octets) ajoutent `modelscope` (6 062 711 octets), `pandas`, et l’extra OCR demande `scipy`. `scipy` 1.18.1 n’a pas de wheel Windows cp311 dans les fichiers publiés (les wheels Windows commencent à cp312). C’est une raison de ne pas prendre PaddleOCR 3.8 sur Python 3.11.9.
- Archives d’inférence, en-tête HTTP seulement : `en_PP-OCRv4_rec_infer.tar` 10 240 000 octets ; `en_PP-OCRv3_det_infer.tar` 4 003 840 octets ; `en_PP-OCRv3_rec_infer.tar` 9 963 520 octets. L’URL de détection v4 essayée a répondu 404. La taille exacte du premier téléchargement de modèles au premier import reste non mesurée.

Durée : estimation, pas une mesure. Installation et premier texte sur la facture déjà connue : de l’ordre d’une à quelques heures, surtout si OpenCV ou NumPy cassent l’import. Durée réelle non mesurée.

Risques : Windows, Python 3.11.9, CPU seulement. PaddleOCR 2.8 avec Paddle 3.3.1 n’est pas un couple vérifié. PaddleOCR 3.8 avec `scipy` sans wheel cp311 est un mauvais couple. Le moteur par défaut reste EasyOCR. Paddle ne part qu’après l’arrêt des modèles déjà chargés.

## 8. Mistral

Méthode la plus légère sur F: : `ollama pull mistral:7b` avec le même `OLLAMA_MODELS` sur F:. Page `https://ollama.com/library/mistral` : `mistral:latest` et `mistral:7b`, 4,4 Go. Aucune étiquette Mistral plus petite n’a été retenue dans ce contrôle.

RAM pour l’exécuter : non mesuré. Le fichier publié de 4,4 Go dépasse à lui seul les 1643 Mo libres. Le chargement est impossible dans l’état actuel. La FAQ lue ne donne pas un chiffre de RAM minimum pour ce 7B.

Disque F: : 4,4 Go publiés. Le disque peut le contenir. Il ne faut pas le télécharger tant que les étapes précédentes ne sont pas déchargées, et tant que la RAM libre n’a pas été remesurée.

Dépendances supplémentaires : aucune pile Python nouvelle.

Durée : estimation, pas une mesure. Le téléchargement de 4,4 Go est plus long que celui de Llama 1B. L’essai facture n’a de sens qu’après un chargement réussi. Durée réelle non mesurée.

Risques : CPU seulement, 16 024 Mo au total. Un 7B peut rester trop lourd même après avoir fermé quelques applications. Pas de cloud. Qwen reste le défaut. Mistral est le dernier de la suite, jamais en parallèle.

## 9. Hors de cette suite

FastAPI, PostgreSQL, MongoDB, frontend, Celery et n8n ne sont pas des tâches de ce plan. Ils ne sont pas modifiés.

Ne pas ajouter de cinquième catégorie. Ne pas rescorer FUNSD. Ne pas déclarer le français prêt. Ne pas remplacer EasyOCR ni Tesseract. Ne pas lancer les cinq installations dans la même session.

## 10. Prochaine action unique

Ne rien télécharger maintenant.

La RAM libre est de 1643 Mo. La suite ne commence pas tant que l’utilisateur n’a pas libéré de la RAM lui-même. Aucun processus n’est arrêté depuis ce plan.

Quand une nouvelle mesure de RAM libre dépasse nettement 1,3 Go de marge au-dessus de ce qui est déjà chargé, la première autorisation à donner, et la seule, est :

- nom : `llama3.2:1b`
- taille publiée : 1,3 Go
- emplacement : `OLLAMA_MODELS` vers `F:\idp-models\ollama`
- essai : une facture déjà connue, puis déchargement, sans changer le modèle par défaut

Ce pull n’est pas lancé tant que l’utilisateur n’a pas dit oui, et il n’est pas lancé sur la mesure actuelle de 1643 Mo. LayoutLM, Donut, PaddleOCR et Mistral attendent chacun leur tour et une autorisation séparée. La partie IA n’est pas finissable aujourd’hui.
