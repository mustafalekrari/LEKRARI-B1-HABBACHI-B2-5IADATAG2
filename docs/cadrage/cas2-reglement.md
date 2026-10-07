# Fiche de cadrage : Questions sur le règlement intérieur

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)

Répondre aux questions des élèves et du personnel sur le règlement intérieur en s'appuyant sur les articles officiels de l'établissement.

## Utilisateur final (obligatoire)

Les élèves, leurs familles et les membres du personnel consultent l'assistant ; un responsable de l'établissement supervise les réponses en cas de doute ou de situation particulière.

## Approche retenue (obligatoire)

Cocher une seule case :

- [ ] Règles métier
- [ ] Machine learning
- [x] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)

Les réponses doivent être tirées des documents officiels existants, et non inventées. (b) Le RAG peut fournir l'article source afin que l'utilisateur vérifie la réponse ; (d) une réponse erronée sur une règle scolaire pourrait induire un élève en erreur, donc l'assistant doit s'abstenir si aucune source pertinente n'est trouvée et orienter vers un responsable.

## Données nécessaires et leur origine (obligatoire)

Il faut les versions à jour et approuvées du règlement intérieur et des documents officiels associés, fournis par l'établissement. Un jeu de questions de test est rédigé ou validé par le personnel ; il ne contient aucune donnée personnelle d'élève.

## Métrique de succès et seuil d'acceptation (obligatoire)

Sur un jeu d'au moins 50 questions validées par l'établissement, au moins 90 % des réponses doivent être exactes et appuyées par un article pertinent cité. Les questions sans réponse dans les documents doivent être correctement refusées dans au moins 95 % des cas.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)

Une réponse incorrecte peut conduire à une mauvaise compréhension des obligations ou des droits d'un élève. La réponse affiche sa source et invite l'utilisateur à contacter la vie scolaire pour les cas ambigus ; un responsable vérifie toute réponse avant qu'elle soit utilisée pour une décision disciplinaire.

## Risques éthiques ou de confidentialité (obligatoire)

Le système ne doit pas inférer de caractéristiques personnelles ni traiter de dossiers individuels d'élèves. Les questions et journaux de consultation sont minimisés, protégés et conservés uniquement selon les règles de l'établissement.

## Approche écartée et pourquoi (facultatif)

Un modèle génératif seul est écarté car il pourrait produire une règle plausible mais absente ou différente du règlement officiel.
