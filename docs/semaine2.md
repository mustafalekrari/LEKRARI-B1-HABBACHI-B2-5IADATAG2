# TP2 — entraînement et analyse des erreurs

**Contribution :** Yazid HABBACHI (membre B)

Le jeu de démonstration est généré de façon déterministe : 290 avis, équilibrés
entre 145 avis positifs et 145 négatifs. Le découpage stratifié (état aléatoire
42) réserve 232 avis à l'entraînement et 58 au test. La vectorisation TF-IDF et
la régression logistique sont regroupées dans un `Pipeline`; elles sont ajustées
uniquement après le découpage, afin d'éviter toute fuite du jeu de test.

La mesure obtenue est un **F1 macro de 0,879**, supérieure au seuil d'acceptation
de 0,85. Le vocabulaire contient 434 termes. La matrice de confusion, lignes =
classe réelle et colonnes = classe prédite, est :

| | Prédit négatif | Prédit positif |
| --- | ---: | ---: |
| Réel négatif | 26 | 3 |
| Réel positif | 4 | 25 |

Les 7 erreurs portent sur des avis mitigés qui inversent le sentiment après
« mais finalement ». Le modèle reconnaît des mots positifs et négatifs, mais le
sac de mots ne représente pas assez la conclusion et l'ordre des propositions.
Pour réduire ces erreurs, il faudrait entraîner sur davantage d'exemples
contextuels, ou employer une représentation qui tient compte du contexte.

Le contrôle C5 a également été exécuté sur Allociné : l'échantillon aléatoire
reproductible de 20 000 avis compte 9 927 avis négatifs et 10 073 positifs.
Le découpage utilise 16 000 avis d'entraînement et 4 000 de test; le vocabulaire
contient 147 455 termes et le F1 macro mesuré est **0,898** (seuil 0,85).

`models/metrics.json` versionne la mesure et son seuil. Le fichier
`models/sentiment.joblib` et le jeu régénérable `data/demo_reviews.csv` restent
hors de Git. Le fichier de métriques reflète le dernier entraînement exécuté.
Pour reconstruire la mesure sur le jeu de démonstration, lancer
`python src/train.py`; l'option `--allocine` réentraîne sur le jeu réel.
