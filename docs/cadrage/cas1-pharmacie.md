# Fiche de cadrage : Ordonnances incomplètes en pharmacie

> Remplir chaque rubrique en une à trois phrases. Les rubriques marquées (obligatoire) sont vérifiées par `pytest`.

## Besoin en une phrase (obligatoire)

Signaler les ordonnances auxquelles il manque un champ obligatoire afin d'aider le pharmacien à les vérifier avant leur traitement.

## Utilisateur final (obligatoire)

Le pharmacien ou le préparateur en pharmacie consulte les champs signalés et décide de la suite à donner à chaque ordonnance.

## Approche retenue (obligatoire)

Cocher une seule case :

- [x] Règles métier
- [ ] Machine learning
- [ ] RAG
- [ ] Modèle génératif seul

## Justification (obligatoire, citer au moins deux critères de la grille : (a) données étiquetées, (b) vérifiabilité, (c) coût par requête, (d) conséquence d'une erreur)

Les champs requis et les règles de vérification sont définis par les procédures applicables, donc une règle métier explicite est préférable à un modèle qui devinerait. (b) Le pharmacien peut voir précisément quel champ manque et quelle règle s'applique ; (d) une ordonnance signalée à tort ou considérée complète à tort peut avoir des conséquences sur la prise en charge, donc le système ne doit jamais valider ni rejeter seul une ordonnance.

## Données nécessaires et leur origine (obligatoire)

La liste des champs requis vient des procédures validées par la pharmacie et, si nécessaire, des règles applicables. Les essais utilisent uniquement des ordonnances fictives ou synthétiques, sans données de patients réels.

## Métrique de succès et seuil d'acceptation (obligatoire)

Sur un jeu de cas fictifs vérifiés par un pharmacien, le système doit détecter 100 % des champs obligatoires volontairement manquants et identifier correctement le champ en défaut dans au moins 95 % des cas. Tout échec bloque la mise en service jusqu'à correction et nouvelle vérification.

## Conséquence d'une erreur et validation humaine prévue (obligatoire)

Un champ manquant non détecté pourrait retarder une vérification ou contribuer à une erreur de traitement ; une alerte injustifiée peut aussi retarder la délivrance. Le pharmacien vérifie chaque ordonnance signalée et garde la décision finale avant toute délivrance.

## Risques éthiques ou de confidentialité (obligatoire)

Une ordonnance contient des données de santé particulièrement sensibles. Le prototype ne doit traiter que des données fictives ou synthétiques ; tout usage réel nécessiterait une validation juridique, des accès restreints, une sécurisation et une minimisation des données.

## Approche écartée et pourquoi (facultatif)

Le machine learning est écarté car la présence de champs connus se vérifie directement avec des règles explicites et un modèle serait moins transparent.
