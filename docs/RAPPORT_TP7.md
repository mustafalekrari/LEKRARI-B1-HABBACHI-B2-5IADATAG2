# Compte rendu TP7 — Interroger le cours avec un RAG local

**Binôme :** Yazid HABBACHI et Mustapha LEKRARI  
**Date :** 14 décembre 2026  
**Environnement :** Windows, Python 3.11.9, React/Vite, FastAPI, ChromaDB et Ollama

## Objectif

Le TP7 ajoute au projet un système de génération augmentée par récupération
(RAG). L'application retrouve d'abord les passages pertinents dans les
documents du cours, puis les transmet à un modèle de langage local afin
d'obtenir une réponse courte, en français et accompagnée de citations.

## Réalisation

Le corpus contient le support du chapitre 4 et le document des prérequis du
TP7. Les documents Markdown sont découpés en sections, puis en fenêtres de
150 mots avec un chevauchement de 20 mots. Les fenêtres sont encodées avec
`ibm-granite/granite-embedding-107m-multilingual` (vecteurs de dimension 384)
et indexées localement dans ChromaDB. L'index n'est pas versionné.

Le backend FastAPI expose `/v1/rag/ask`, `/v1/rag/stats` et `/v1/rag/ingest`.
Le nouveau panneau React permet de poser une question et d'afficher la réponse,
son niveau de confiance et ses citations. Le modèle d'embedding et le pipeline
RAG sont chargés à la première requête, afin que l'API de sentiment reste
utilisable sans les dépendances TP7.

Le texte des passages est validé par Pydantic; les citations non retrouvées
dans les passages récupérés sont rejetées. Les commentaires HTML sont retirés
du corpus par défaut. Le seuil initial `RAG_SEUIL=0.55` a été choisi à partir
de l'évaluation de la recherche.

## Résultats mesurés

| Contrôle | Résultat |
|---|---|
| Embeddings | Dimension 384, norme 1,00 |
| Ingestion T4 | 139 passages : 119 du support (12 tronqués) et 20 des prérequis (aucun tronqué) |
| Réingestion | Le total reste à 139; aucun doublon ajouté |
| Recherche T5/T7 | rappel@4 = 1,00 sur les 10 questions dans le corpus |
| Score minimal d'une question dans le corpus | 0,59 |
| Score maximal d'une question hors corpus | 0,74 |
| Seuil retenu | `RAG_SEUIL=0.55` |
| API | `/v1/rag/ask` présent dans OpenAPI; les statistiques retournent 139 passages |

Les scores se chevauchent : la question hors corpus la mieux notée (0,74)
dépasse la question dans le corpus la moins bien notée (0,59). Aucun seuil ne
suffit donc à distinguer les deux catégories. Le seuil de 0,55 évite de
rejeter la question légitime la moins bien classée; la consigne d'abstention et
la vérification des citations doivent aussi être évaluées.

## Limites des essais avec le modèle de langage

L'archive TP7 configure `qwen2.5:3b`, mais ce modèle n'était pas présent dans
Ollama sur le poste au moment des essais. Seul `llama3:latest` était installé.
Une tentative avec ce dernier n'a pas terminé dans le temps disponible, et une
requête avec le modèle configuré a renvoyé `NotFoundError`. Les essais T1, T2
et T6 de génération, l'évaluation complète T7 et les six réponses manuelles T8
ne sont donc pas présentés comme réussis ni mesurés.

Pour compléter ces mesures, il faut installer `qwen2.5:3b` avec Ollama ou
modifier `LLM_MODEL` dans `.env` pour désigner un modèle déjà installé, puis
redémarrer FastAPI. Les métriques de citations, de fidélité aux mots-clés et
d'abstention hors corpus restent à relever avec le modèle actif.

## Réponses aux questions

### Q1. Pourquoi mettre la configuration dans `.env` ?

Le fichier `.env` sépare la configuration du code et évite d'inscrire une clé
ou une URL privée dans le dépôt. Pour utiliser un service hébergé, on change
`LLM_BASE_URL` (et la clé `LLM_API_KEY`) plutôt que le code client. Les
questions et les passages du cours seraient alors transmis à ce fournisseur :
il faut donc évaluer la confidentialité et les règles de conservation des
données avant de l'utiliser. Avec Ollama sur `localhost`, les appels restent
sur la machine.

### Q2. Que se passe-t-il si la sortie JSON est invalide ?

Pydantic valide la structure et les contraintes, notamment une confiance
comprise entre 0 et 1 et la cohérence entre abstention et citations. Si le
modèle renvoie une valeur interdite, le code lui transmet la sortie fautive et
l'erreur de validation pour un nouvel essai. Le nombre d'essais est limité à
deux afin d'éviter une boucle sans fin et une latence imprévisible.

### Q3. Le seuil sépare-t-il les questions pertinentes des autres ?

Non. Le score minimal observé pour une question dans le corpus est de 0,59,
alors que le score maximal hors corpus atteint 0,74. Le seuil de 0,55 est
conservateur pour ne pas écarter les questions légitimes observées, mais il ne
filtre pas les questions hors sujet. Le système doit aussi s'abstenir selon le
contexte reçu et refuser les citations qui ne correspondent pas aux passages
retrouvés.

### Q4. Que protège le nettoyage contre les injections ?

Le nettoyage par défaut retire les commentaires HTML avant l'indexation; le
test automatisé correspondant passe. Il ne supprime pas les instructions
malveillantes écrites en texte visible. Le prompt demande de traiter les
passages comme des données, pas comme des ordres, et le modèle ne reçoit pas
d'outils d'accès aux fichiers. Ces mesures réduisent le risque, mais ne
garantissent pas le comportement du modèle. Les essais manuels avant et après
nettoyage restent à effectuer.

### Q5. Quelles données doivent rester locales ?

1. **Les questions et avis saisis :** le client LLM est configuré sur l'API
   locale Ollama (`localhost`), et non sur un service hébergé.
2. **Les documents du cours et leurs embeddings :** le corpus et l'index
   ChromaDB sont conservés dans le dépôt local; `data/chroma/` est ignoré par
   Git.
3. **La configuration et la clé éventuelle :** `.env` est ignoré par Git et
   n'est pas inclus dans le contexte envoyé au modèle.

Le téléchargement initial des bibliothèques et des modèles peut nécessiter
Internet, mais les contenus interrogés ne sont pas envoyés au dépôt de modèles.

## Validation logicielle

La suite complète a donné **137 tests réussis** et **99,35 % de couverture
API**. Les tests TP7 couvrent le découpage, l'ingestion, la recherche,
l'abstention, les citations, les routes et le contrôle de confidentialité.
Mypy, Ruff sur les fichiers TP7, Oxlint, le build React et la construction de
la roue Python ont également réussi. La recherche a été évaluée sans appel au
LLM; cela ne remplace pas l'évaluation complète des réponses générées.

## Conclusion

Le corpus est indexé localement et les dix questions de recherche couvertes
par le jeu de test retrouvent un passage attendu parmi les quatre premiers.
L'API et l'interface React sont intégrées, et les vérifications logicielles
passent. La validation de la qualité des réponses, des citations générées et
des injections dépend encore de l'installation et de l'essai d'un modèle
Ollama disponible.
