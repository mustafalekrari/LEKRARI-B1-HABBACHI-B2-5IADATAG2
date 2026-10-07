# Fiche de cadrage : Agent de planification de la chaîne d'approvisionnement (sujet n°30)

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)

Construire un plan d'approvisionnement et de production multi-sites cohérent, et proposer des plans de repli chiffrés en cas de perturbation (retard fournisseur, grève, pic de demande).

## Utilisateur final (obligatoire)

Les planificateurs supply chain et le responsable S&OP d'un groupe industriel multi-usines.

## Approche retenue (obligatoire)

Cocher une seule case :

- [ ] Règles métier
- [x] Machine learning
- [ ] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)

(a) L'ERP contient plusieurs années d'historique de ventes, de stocks et de délais fournisseurs réels, qui permettent d'entraîner des modèles de prévision de la demande et du risque de retard. (c) Il faut des milliers de prévisions par produit, site et semaine, et de nombreuses simulations : un modèle ML et un solveur coûtent presque rien par exécution, un LLM par calcul serait trop cher. (b) Les chiffres viennent d'un moteur d'optimisation sous contraintes (capacités, stocks, délais) ; le LLM sert seulement à expliquer les compromis coût / service / risque. (d) Un mauvais plan entraîne ruptures ou surstocks coûteux : le plan reste une proposition validée par un planificateur.

## Données nécessaires et leur origine (obligatoire)

Historique des ventes et commandes (ERP), nomenclatures et capacités des usines, stocks par site, délais fournisseurs promis et réels, prévisions commerciales ; pour le cours, un jeu de données synthétique.

## Métrique de succès et seuil d'acceptation (obligatoire)

WAPE inférieure ou égale à 20 % à horizon 4 semaines, taux de service OTIF d'au moins 95 % sur les plans simulés, et 100 % des plans respectant les contraintes de capacité et de stock.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)

Une prévision fausse ou un plan irréaliste provoque une rupture client, un arrêt d'usine ou un surstock immobilisé. L'agent propose seulement : le planificateur compare les scénarios et le plan est validé en réunion S&OP avant injection dans l'ERP.

## Risques éthiques ou de confidentialité (obligatoire)

Données fournisseurs, prix et volumes confidentiels : hébergement interne et accès par rôle. Le LLM ne doit jamais inventer de chiffres (traçabilité vers le solveur). La simulation de grève ne doit pas servir à surveiller les salariés.

## Approche écartée et pourquoi (facultatif)

Génératif seul : plans chiffrés non vérifiables. RAG : la réponse vient de calculs, pas de documents. Règles métier seules : insuffisantes pour prévoir une demande et des retards incertains.
