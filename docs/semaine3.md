# TP3 — interface et seuil d'incertitude

**Contribution :** Yazid HABBACHI (membre B)

L'interface Streamlit sépare l'affichage (`ui/app.py`) des fonctions testables
(`ui/helpers.py`) et appelle le même `predict()` que le pipeline TP2. Elle
propose la classification d'un avis, l'analyse d'un CSV avec une colonne
`review`, un résumé, un graphique, un tableau trié et l'export CSV.

Le seuil retenu est **60 %** : en dessous, le verdict devient « à vérifier par
un agent ». Sur les 290 avis du jeu de démonstration, le modèle classe 152 avis
comme négatifs (52,4 %) et envoie 113 avis à la vérification humaine (39,0 %).
Ce taux est important; il rappelle qu'un jeu de démonstration n'est pas un
déploiement en production et qu'il faut ajuster le seuil avec l'équipe métier
selon sa capacité de relecture et le coût d'un avis négatif mal classé.

Les trois contrôles de saisie donnent les résultats suivants :

| Avis | Verdict | Confiance |
| --- | --- | ---: |
| Livraison rapide, produit conforme, je recommande. | Positif | 63,0 % |
| Produit cassé à l'arrivée et service client injoignable. | Négatif | 60,6 % |
| Emballage soigné et notice claire, sauf que ensuite application qui plante. | À vérifier | 59,0 % |

Le dernier exemple illustre l'intérêt du seuil : le modèle penche vers
« positif », mais expose son hésitation au lieu de présenter une décision
automatique comme certaine.
