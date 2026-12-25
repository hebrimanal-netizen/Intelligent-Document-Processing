# Script de soutenance — deux membres

Membres nommés dans le cahier des charges : HEBRI Manal et SIARI Oumaima.

L'historique Git ne contient encore aucun commit. L'auteur de chaque fichier ne peut donc pas être prouvé par Git. La répartition orale ci-dessous est celle demandée pour la soutenance. Elle ne constitue pas une preuve d' authorship individuelle. Les deux membres présentent le même système livré.

Interface finale : React. Streamlit n'est pas l'interface présentée.

Durée indicative : 12 à 15 minutes, plus les questions. Aucune durée maximale officielle n'est inventée ici : le message du professeur disponible est incomplet.

Vidéo finale commentée : elle n'existe pas. Utiliser l'application réelle, ou les captures du dossier `captures_soutenance_2026-12-25`.

## Avant de commencer

- Ouvrir http://127.0.0.1:5173
- Vérifier 40 documents actifs
- Ne pas montrer de mot de passe
- Ne pas dire que le projet est terminé
- Ne pas dire que le TF-IDF a une classe facture entraînée
- Ne pas dire que LayoutLMv3 est fine-tuné ou meilleur que le TF-IDF
- Ne pas dire que Donut est le moteur de production
- Conformité à annoncer : 90 %

## Partie commune — ouverture

**Manal et Oumaima, ensemble, 1 minute**

Écran : page de connexion, puis tableau de bord.

Manal : « Nous présentons Intelligent Document Processing. L'interface finale est React. Le serveur est FastAPI. Les documents sont conservés dans PostgreSQL. »

Oumaima : « Le tableau de bord montre uniquement des chiffres renvoyés par le serveur. Aujourd'hui : 40 documents, 40 traités, 23 à valider. »

Transition : Manal ouvre Documents.

## Partie Manal — lecture, import, facture

**Manal, 5 minutes**

1. Écran Documents. Montrer les quatre catégories et les refus de classification.
2. Écran Importation. Dire : « Les formats acceptés sont PDF, JPG, JPEG et PNG. La lecture standard est le choix par défaut. »
3. Ne pas importer un nouveau fichier si le compte de 40 documents doit rester inchangé. Ouvrir `demo_retest10_invoice.pdf`.
4. Montrer Facture, ACME SA, FAC-001, date d'échéance vide.
5. Dire : « Le champ absent n'est pas inventé. »
6. Montrer la correction possible d'un champ, sans enregistrer une fausse valeur si ce n'est pas nécessaire.
7. Dire : « Le classifieur statistique de production n'a pas de classe facture entraînée. L'affichage Facture vient des règles de titre déjà présentes et de Qwen. »

Transition : « Oumaima présente le classement des autres catégories, la validation et l'automatisation. »

## Partie Oumaima — catégories, validation, automatisation

**Oumaima, 5 minutes**

1. Ouvrir `demo_retest10_contract.pdf` : Contrat, CTR-2026-14.
2. Ouvrir `demo_retest10_form.pdf` : Formulaire.
3. Ouvrir `demo_retest10_administrative.pdf` : document administratif, ADM-7781.
4. Écran Validation humaine : 23 documents à vérifier.
5. Écran Automatisation : notifications et workflows réels.
6. Dire : « n8n appelle FastAPI. Celery et Redis exécutent les tâches. MongoDB conserve une copie lorsque le service répond. »
7. Écran Paramètres : compte, thème, état du service. Ne pas ouvrir de liste technique de modèles.

Transition : retour tableau de bord, partie commune.

## Partie commune — limites et conclusion

**Manal et Oumaima, 2 minutes**

Oumaima : « Deux exigences du barème restent non faites : la classe facture dans le classifieur statistique, et LayoutLMv3 comme classifieur intégré. »

Manal : « PaddleOCR a lu la facture de test. Il n'est pas le moteur par défaut. LayoutLMv3 a proposé Formulaire pour la facture live. Donut a déjà produit une lecture autonome, mais le service refuse aujourd'hui le chargement faute de mémoire. Nous ne le présentons pas comme moteur de production. »

Ensemble : « Conformité réelle : 90 %. Les 40 documents actifs et les 7 documents supprimés sont conservés. »

## Questions probables

1. **Pourquoi la facture est-elle affichée Facture si le TF-IDF dit formulaire ?**  
   Parce que l'affichage métier utilise les règles de titre déjà présentes et Qwen. Le TF-IDF de production n'a pas de classe facture. Le score formulaire peut coexister. Aucune règle n'a été ajoutée pour forcer Facture.

2. **Avez-vous entraîné la classe facture ?**  
   Des candidats ont été entraînés et mesurés. Ils reconnaissent MIDD, mais 0 facture live sur 10. Ils n'ont pas été intégrés. Le modèle de production est conservé.

3. **PaddleOCR est-il intégré ?**  
   Il peut être choisi et il a lu des documents réels. EasyOCR reste le moteur par défaut. Un repli EasyOCR existe si aucun texte n'est lu.

4. **LayoutLMv3 est-il fine-tuné ?**  
   Non. L'encodeur est gelé. Une tête logistique a été mesurée. Ce n'est pas un fine-tuning.

5. **LayoutLMv3 remplace-t-il le classifieur de production ?**  
   Non. Sur le test remesuré, il n'est pas meilleur que le TF-IDF. Sur la facture live, il a proposé Formulaire.

6. **Donut est-il intégré en production ?**  
   Non. Une inférence autonome a déjà lu FAC-001. Le service FastAPI/Celery existe. Pendant cette passe, le chargement a été refusé faute de mémoire. EasyOCR reste le texte de production.

7. **Pourquoi unknown ?**  
   `unknown` est un refus, pas une catégorie métier. Le document part en revue.

8. **Les champs manquants sont-ils inventés ?**  
   Non. La date d'échéance de la facture de démonstration reste vide.

9. **Où sont les données ?**  
   PostgreSQL pour les documents et les résultats. MongoDB pour une copie exploitable. Les fichiers originaux restent sur disque.

10. **n8n fait-il le traitement à la place de FastAPI ?**  
    Non. n8n appelle FastAPI. FastAPI reste le serveur de traitement.

11. **Pourquoi React et non Streamlit ?**  
    Le cahier des charges autorise Streamlit ou React. L'interface finale livrée est React.

12. **Quel modèle de langage est utilisé ?**  
    Qwen2.5:1.5b via Ollama, en local. Llama et Mistral ne sont pas le modèle en service.

13. **Les tests touchent-ils la base de production ?**  
    Non. Les tests backend utilisent `idp_test`. Ils refusent `idp` et ne font pas `drop_all`.

14. **Combien de documents conservez-vous ?**  
    40 actifs et 7 supprimés, vérifiés pendant cette livraison.

15. **Le projet est-il terminé à 100 % ?**  
    Non. Le barème de 20 exigences donne 18 faites, soit 90 %. Les deux exigences restantes sont la classe facture TF-IDF et LayoutLMv3 comme classifieur intégré.

## Phrases à ne pas dire

- « Tous les modèles du cahier des charges sont en production. »
- « Donut a remplacé EasyOCR. »
- « LayoutLMv3 est le classifieur final. »
- « La vidéo finale est déjà montée. »
- « Le dépôt GitHub est public. »
