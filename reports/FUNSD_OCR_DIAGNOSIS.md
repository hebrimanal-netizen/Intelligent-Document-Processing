# Diagnostic OCR FUNSD

Écrit avant tout changement du scorer ou du prétraitement. Les nombres « avant » viennent de `tests/ai/funsd_test_subset_scores.json`. La formule CER/WER n’a pas été modifiée.

## Formule

`cer` est la distance de Levenshtein des caractères divisée par la longueur de la référence. `wer` fait la même chose sur les mots séparés par des espaces. Vérification reprise sur un exemple court, sans jeu de données : `cer("kitten", "sitting")` = 0,5 et `wer("the dog", "the cat")` = 0,5. Le test `tests/ai/test_metrics.py` attend déjà ces valeurs. La formule n’explique pas le score FUNSD. Elle n’a pas été ajustée pour l’améliorer.

## Sous-ensemble officiel, tel que scoré

Images de `testing_data`, dans l’ordre alphabétique des cinq premières : `82092117.png`, `82200067_0069.png`, `82250337_0338.png`, `82251504.png`, `82252956_2958.png`.

| Image | CER | WER | Mots référence | Mots OCR | Caractères référence | Caractères OCR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 82092117.png | 0.80817843866171 | 0.9865470852017937 | 223 | 105 | 1345 | 590 |
| 82200067_0069.png | 0.8922155688622755 | 0.9940119760479041 | 167 | 60 | 835 | 300 |
| 82250337_0338.png | 0.8798798798798799 | 0.9953271028037384 | 214 | 102 | 1332 | 534 |
| 82251504.png | 0.7915726109857035 | 0.9954954954954955 | 222 | 100 | 1329 | 695 |
| 82252956_2958.png | 0.8425787106446777 | 0.9823008849557522 | 113 | 75 | 667 | 416 |

Moyenne : CER 0.8428850418068494, WER 0.9907365089009368. Le jeu complet n’a pas été scoré.

## Causes écartées

La référence est la jointure des mots FUNSD triés par `(box[1], box[0])`, séparés par une espace. L’hypothèse est le texte des lignes EasyOCR, séparé par des sauts de ligne. Ce n’est pas la cause principale.

Recalcul sur les textes déjà enregistrés, sans nouvel OCR :

| Image | CER espaces normalisés | CER minuscules et alphanumérique | Mots OCR présents dans la référence |
| --- | ---: | ---: | ---: |
| 82092117.png | 0.7732 | 0.7413 | 9 / 104 |
| 82200067_0069.png | 0.8491 | 0.7828 | 2 / 58 |
| 82250337_0338.png | 0.8288 | 0.7699 | 8 / 102 |
| 82251504.png | 0.7645 | 0.7335 | 3 / 100 |
| 82252956_2958.png | 0.7886 | 0.7247 | 6 / 78 |

La casse, la ponctuation et les sauts de ligne ne font baisser le CER que d’environ 0,04 à 0,07. Le WER alphanumérique reste au-dessus de 0,97. Presque aucun mot OCR n’existe dans la référence. Un simple décalage d’ordre de lecture laisserait les mêmes mots. Ce n’est pas le cas.

Les cinq images font 754×1000 pixels. `AI_MAX_IMAGE_SIDE` vaut 1800, donc aucune n’est réduite. Le score ne vient pas d’une perte de résolution.

Les documents sont des formulaires anglais (fax, tableaux). Le passage a utilisé EasyOCR anglais, pas le modèle latin. Les erreurs sont des mots anglais déformés, par exemple la référence `Attorney General` et `CONFIDENTIAL FACSIMILE` devient `Attornoy Gonorsi` et `COMIDEMTLAL AACAMILE` sur `82092117.png`. Ce n’est pas un document français lu avec le mauvais modèle.

## Cause retenue

EasyOCR anglais reconnaît mal ce texte de fax, et le prétraitement commun peut encore l’abîmer. Sur les cinq images, le flou médian 3×3 et le CLAHE sont appliqués. Le redressement a tourné deux images : `82200067_0069.png` de 1,655 degré et `82250337_0338.png` de 2,603 degrés. Les trois autres sont restées à 0 degré et ont quand même un CER entre 0,79 et 0,84. Le redressement n’est donc pas la seule cause. Le texte reconnu est à la fois plus court (environ la moitié des caractères) et faux. La segmentation manque des zones, et les zones lues sont mal décodées.

## Changement justifié, pas encore mesuré ici

Le passage suivant a lu les pixels d’origine, sans flou médian, sans CLAHE et sans redressement. La formule CER/WER n’a pas changé. Le pipeline facture n’a pas été modifié pour cela. L’ancien fichier `tests/ai/funsd_test_subset_scores.json` n’a pas été réécrit. Le nouveau résultat est `tests/ai/funsd_test_slice15_original_pixels.json`.

## Après : mêmes cinq images, pixels d’origine

| Image | CER avant | WER avant | CER après | WER après |
| --- | ---: | ---: | ---: | ---: |
| 82092117.png | 0.80817843866171 | 0.9865470852017937 | 0.5256505576208178 | 0.7533632286995515 |
| 82200067_0069.png | 0.8922155688622755 | 0.9940119760479041 | 0.555688622754491 | 0.7664670658682635 |
| 82250337_0338.png | 0.8798798798798799 | 0.9953271028037384 | 0.5803303303303303 | 0.8084112149532711 |
| 82251504.png | 0.7915726109857035 | 0.9954954954954955 | 0.42814145974416856 | 0.7522522522522522 |
| 82252956_2958.png | 0.8425787106446777 | 0.9823008849557522 | 0.5892053973013494 | 0.7256637168141593 |

Moyenne de ces cinq : CER 0.5358032735502314, WER 0.7612314957174995. Avant : CER 0.8428850418068494, WER 0.9907365089009368.

Le texte est plus lisible. Sur `82092117.png`, l’hypothèse contient maintenant `Attorney General`, `Betty D. Montgomery` et `CONFIDENTIAL FACSIMILE`, au lieu de `Attornoy Gonorsi` et `COMIDEMTLAL AACAMILE`. Il reste des mots faux (`Geongs Baroody`, `42Q9B`). Le score n’est pas devenu un succès.

## Quinze images de test, pixels d’origine

Les quinze premières images alphabétiques de `testing_data`, y compris les cinq ci-dessus. Les 35 autres images de test et les 149 d’entraînement n’ont pas été scorées.

Moyenne de ces 15 seulement : CER 0.5458535363233981, WER 0.7624367604466935.

| Image | CER | WER |
| --- | ---: | ---: |
| 82092117.png | 0.5256505576208178 | 0.7533632286995515 |
| 82200067_0069.png | 0.555688622754491 | 0.7664670658682635 |
| 82250337_0338.png | 0.5803303303303303 | 0.8084112149532711 |
| 82251504.png | 0.42814145974416856 | 0.7522522522522522 |
| 82252956_2958.png | 0.5892053973013494 | 0.7256637168141593 |
| 82253058_3059.png | 0.4803675856307435 | 0.7700534759358288 |
| 82253245_3247.png | 0.5891354246365723 | 0.7606837606837606 |
| 82253362_3364.png | 0.5452302631578947 | 0.7675438596491229 |
| 82254765.png | 0.47641509433962265 | 0.7413793103448276 |
| 82491256.png | 0.4612159329140461 | 0.6197183098591549 |
| 82504862.png | 0.5720720720720721 | 0.7142857142857143 |
| 82562350.png | 0.5970790378006873 | 0.8385416666666666 |
| 82573104.png | 0.6699875466998755 | 0.8592592592592593 |
| 82837252.png | 0.5265700483091788 | 0.7589285714285714 |
| 83443897.png | 0.5907136715391229 | 0.8 |

## Les 50 images officielles de test, pixels d’origine

Même méthode que les 15 images : pixels d’origine, sans flou médian, sans CLAHE, sans redressement, même CER/WER. Fichier nouveau : `tests/ai/funsd_test50_original_pixels.json`. Les fichiers des 5 et des 15 images n’ont pas été réécrits. Aucune image d’entraînement n’a été scorée. `preprocess` vaut false. 50 scores, aucun null.

Moyenne des 50 : CER **0.5569094704946305**, WER **0.7694541964481126**.

Comparaison, sans modifier les chiffres déjà publiés :

| Périmètre | CER | WER |
| --- | ---: | ---: |
| 5 images après pixels d’origine | 0.5358032735502314 | 0.7612314957174995 |
| 15 images | 0.5458535363233981 | 0.7624367604466935 |
| 50 images de test | 0.5569094704946305 | 0.7694541964481126 |

La moyenne des 50 est un peu plus haute que celle des 15. Ce n’est pas une extrapolation : chaque image a été lue.

Documents les plus difficiles, CER le plus haut :

| Image | CER | WER |
| --- | ---: | ---: |
| 83635935.png | 0.7319711538461539 | 1.0070921985815602 |
| 87528380.png | 0.7036071273359409 | 0.8418491484184915 |
| 87125460.png | 0.6735159817351598 | 0.7777777777777778 |
| 82573104.png | 0.6699875466998755 | 0.8592592592592593 |
| 83553333_3334.png | 0.6661251015434606 | 0.8235294117647058 |
| 83573282.png | 0.664756446991404 | 0.862876254180602 |
| 93106788.png | 0.6591836734693878 | 0.909967845659164 |
| 91814768_91814769.png | 0.6510344827586206 | 0.800561797752809 |

Le WER peut dépasser 1 quand l’hypothèse a plus d’erreurs que de mots de référence. C’est le cas de `83635935.png`.

Lecture qualitative, sans nouvel essai de prétraitement : `83635935.png` est un en-tête de fax. La référence contient `LOEWS CORPORATION`, `BARRY HIRSCH` et `CONFIDENTIAL`. L’hypothèse contient `LcZLS CCRP LEGAL`, `BARAY HIASCH` et `CQNEIDENTLAL`. Les lettres se confondent (O/0, I/1, B/8) et des mots sont coupés. Aucune expérience de réglage n’a été lancée sur l’entraînement. Le jeu de test n’a pas servi à choisir un nouveau prétraitement. Le chiffre officiel des 50 reste cette méthode.

| Image | CER | WER |
| --- | ---: | ---: |
| 82092117.png | 0.5256505576208178 | 0.7533632286995515 |
| 82200067_0069.png | 0.555688622754491 | 0.7664670658682635 |
| 82250337_0338.png | 0.5803303303303303 | 0.8084112149532711 |
| 82251504.png | 0.42814145974416856 | 0.7522522522522522 |
| 82252956_2958.png | 0.5892053973013494 | 0.7256637168141593 |
| 82253058_3059.png | 0.4803675856307435 | 0.7700534759358288 |
| 82253245_3247.png | 0.5891354246365723 | 0.7606837606837606 |
| 82253362_3364.png | 0.5452302631578947 | 0.7675438596491229 |
| 82254765.png | 0.47641509433962265 | 0.7413793103448276 |
| 82491256.png | 0.4612159329140461 | 0.6197183098591549 |
| 82504862.png | 0.5720720720720721 | 0.7142857142857143 |
| 82562350.png | 0.5970790378006873 | 0.8385416666666666 |
| 82573104.png | 0.6699875466998755 | 0.8592592592592593 |
| 82837252.png | 0.5265700483091788 | 0.7589285714285714 |
| 83443897.png | 0.5907136715391229 | 0.8 |
| 83553333_3334.png | 0.6661251015434606 | 0.8235294117647058 |
| 83573282.png | 0.664756446991404 | 0.862876254180602 |
| 83594639.png | 0.5511363636363636 | 0.7931034482758621 |
| 83624198.png | 0.6149122807017544 | 0.8421052631578947 |
| 83635935.png | 0.7319711538461539 | 1.0070921985815602 |
| 83641919_1921.png | 0.543138866064092 | 0.7320574162679426 |
| 83772145.png | 0.6017881705639615 | 0.8135593220338984 |
| 83823750.png | 0.5868263473053892 | 0.8159509202453987 |
| 83996357.png | 0.4688995215311005 | 0.673469387755102 |
| 85201976.png | 0.48096192384769537 | 0.65 |
| 85240939.png | 0.4306122448979592 | 0.7987012987012987 |
| 85540866.png | 0.27638190954773867 | 0.52 |
| 85629964.png | 0.35828025477707004 | 0.776595744680851 |
| 86075409_5410.png | 0.5318559556786704 | 0.8 |
| 86079776_9777.png | 0.589626239511823 | 0.8 |
| 86220490.png | 0.5248868778280543 | 0.5866666666666667 |
| 86230203_0206.png | 0.6129032258064516 | 0.8467153284671532 |
| 86236474_6476.png | 0.5119798234552333 | 0.711864406779661 |
| 86244113.png | 0.3739669421487603 | 0.525 |
| 86263525.png | 0.645045045045045 | 0.7555555555555555 |
| 86328049_8050.png | 0.3929203539823009 | 0.7185929648241206 |
| 87086073.png | 0.6126373626373627 | 0.7142857142857143 |
| 87093315_87093318.png | 0.5316901408450704 | 0.7371134020618557 |
| 87125460.png | 0.6735159817351598 | 0.7777777777777778 |
| 87137840.png | 0.5883495145631068 | 0.881578947368421 |
| 87147607.png | 0.48515625 | 0.6617647058823529 |
| 87332450.png | 0.5517241379310345 | 0.775 |
| 87428306.png | 0.6423423423423423 | 0.8342245989304813 |
| 87528321.png | 0.6331983805668017 | 0.8535353535353535 |
| 87528380.png | 0.7036071273359409 | 0.8418491484184915 |
| 87594142_87594144.png | 0.6179856115107913 | 0.8558352402745996 |
| 89856243.png | 0.6347243688820196 | 0.8392282958199357 |
| 91814768_91814769.png | 0.6510344827586206 | 0.800561797752809 |
| 92380595.png | 0.5135460565924143 | 0.7 |
| 93106788.png | 0.6591836734693878 | 0.909967845659164 |
