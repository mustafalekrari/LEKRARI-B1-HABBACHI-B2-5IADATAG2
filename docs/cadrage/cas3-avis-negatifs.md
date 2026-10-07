# Fiche de cadrage : Priorisation des avis négatifs

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)

Repérer et classer les avis clients négatifs afin que l'équipe du site e-commerce puisse les examiner en priorité.

## Utilisateur final (obligatoire)

L'équipe du service client consulte la file des avis signalés et choisit lesquels nécessitent une réponse ou un suivi.

## Approche retenue (obligatoire)

Cocher une seule case :

- [ ] Règles métier
- [x] Machine learning
- [ ] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)

Les avis sont nombreux et leur tonalité peut être apprise à partir d'exemples annotés. (a) Des avis historiques peuvent être étiquetés comme négatifs ou non négatifs ; (c) un classifieur peut traiter un grand volume à faible coût par avis. (d) Un avis négatif manqué retarde le suivi, mais un humain reste responsable de la réponse et de toute action envers le client.

## Données nécessaires et leur origine (obligatoire)

Un jeu d'avis clients accompagné d'étiquettes de sentiment, constitué à partir d'avis publics ou d'exemples fictifs et annoté selon des consignes claires. Les noms, coordonnées, numéros de commande et autres identifiants sont supprimés avant l'entraînement et l'évaluation.

## Métrique de succès et seuil d'acceptation (obligatoire)

Sur un jeu de test représentatif, séparé des données d'entraînement, le rappel de la classe « négatif » doit atteindre au moins 0,90 et sa précision au moins 0,75. Les résultats sont aussi examinés par catégorie de produit afin de repérer les performances inégales.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)

Un avis négatif classé à tort comme non négatif peut ne pas recevoir de réponse rapidement ; un avis positif signalé à tort augmente le travail de l'équipe. Un membre du service client vérifie les avis prioritaires avant de répondre ou de prendre une décision.

## Risques éthiques ou de confidentialité (obligatoire)

Les avis peuvent contenir des données personnelles ou des propos sensibles : ils doivent être anonymisés et leur accès limité. Le classement ne doit pas servir à pénaliser un client, et les erreurs ainsi que les biais liés au langage ou aux catégories de produits doivent être surveillés.

## Approche écartée et pourquoi (facultatif)

Les règles par mots-clés sont écartées comme approche principale car une même expression peut être positive ou négative selon le contexte et les formulations sont variées.
