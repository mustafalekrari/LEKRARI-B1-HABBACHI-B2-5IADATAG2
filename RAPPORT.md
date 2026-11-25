# Rapport TP5 - MLflow et DVC

## Résultats des essais

| n-gramme | F1 macro | Identifiant du run MLflow |
|---|---:|---|
| 1 | 0.9136 | ad2252386eef4469967ad6e32122d307 |
| 2 | 0.8964 | e06a0eda52e74456b6e160e777ac7ecd |
| 3 | 0.8961 | e49e4b71c78e4a60a79a7b8edb53eeaf |

## Réponses

### Pourquoi des n-grammes plus longs ne gagnent pas toujours ?

Sur un petit jeu de données, les bigrammes ou trigrammes sont plus nombreux et plus
spécifiques. Ils apparaissent peu souvent dans les données d'entraînement et peuvent
introduire du surapprentissage, du bruit et une matrice TF-IDF plus creuse. Les mots
isolés sont plus fréquents et généralisent mieux sur les avis de test.

### Différence entre `dvc.yaml` et `MLproject`

`dvc.yaml` décrit et versionne le pipeline complet : préparation des données,
entraînerment, dépendances, paramètres, sorties et métriques. DVC sait relancer
sélectivement les étapes et exploiter son cache.

`MLproject` décrit uniquement un point d'entrée MLflow, ici l'entraînement, ainsi que
ses paramètres et son environnement. Il ne déclare pas la préparation des données,
les dépendances amont ni la totalité des sorties du pipeline. Il ne peut donc pas
remplacer DVC pour reproduire automatiquement le pipeline complet.

## Promotion

Le meilleur run est celui de `ngram_max=1`, avec un F1 de 0.9136. Il a été enregistré
sous le nom `sentiment`, puis placé dans l'alias `champion` en version 1.

Le seuil `promote.min_f1` est fixé à **0.80**. Ce seuil laisse une marge de sécurité
au-dessus du seuil d'acceptation pédagogique tout en rejetant un modèle dont la
performance globale serait insuffisante. Il peut être augmenté après validation sur
un jeu plus représentatif ou sur les données de production.

## Validation

Commande exécutée : `python -m pytest -q`

Résultat obtenu : **113 passed**.
