# Semaine 6 : le paquet, notes du binôme

> Trois questions, quelques phrases chacune. Répondez avec ce que vous avez observé.

## 1. Pourquoi le modèle n'est-il pas dans la roue ? Comment le paquet le trouve-t-il ?

Le modèle (`models/sentiment.joblib`) est un artefact régénérable : il se reconstruit avec `python src/train.py`, il n'est pas versionné dans Git, et il ne se relit qu'avec la version de scikit-learn qui l'a produit. Le mettre dans la roue mélangerait le code et les données. `[tool.setuptools] packages` limite donc la roue à `api`, `sentiment_app` et `ui`. Le paquet trouve le modèle avec `sentiment_app.predict.chemin_modele()`, qui lit la variable `SENTIMENT_MODELE` et retombe sinon sur `models/sentiment.joblib` à la racine du dépôt. Installée hors du dépôt, la roue cherche dans `site-packages/models/` et affiche « modèle introuvable », avec un code de sortie 1, tant que la variable n'est pas définie.

## 2. Qu'est-ce qui a changé dans api/model.py quand predict() est entré dans le paquet, et pourquoi est-ce mieux ?

Avant, `api/model.py` importait `src.predict`, qui n'est qu'un dossier du dépôt : l'API ne marchait que lancée depuis la racine, et la roue, qui ne contient pas `src/`, aurait été inutilisable. Maintenant, `api/model.py` importe `from sentiment_app.predict import Prediction, predict` et `load_model as charger_modele` : il dépend d'un vrai paquet, installé avec la roue, sans toucher à `sys.path`. Nous avons aussi ajouté `load_model = load_classifier`, le nom qu'utilise `sentiment predict`, pour que la commande passe par le même seuil d'abstention que l'API. Le test `test_l_api_ne_bricole_plus_le_chemin_de_python` le vérifie, et ruff et mypy restent muets.

## 3. La roue installée hors du dépôt : qu'a-t-il fallu lui fournir, et pourquoi scikit-learn est-il épinglé dans pyproject.toml ?

Il a fallu fournir une seule chose : le modèle, par `SENTIMENT_MODELE`. pip a installé seul les dépendances déclarées dans les métadonnées de la roue (fastapi 0.115, uvicorn 0.30, pydantic, scikit-learn 1.5.2, joblib). scikit-learn est épinglé en `>=1.5,<1.6` parce qu'un modèle sauvegardé avec joblib ne se relit de façon fiable qu'avec la version de scikit-learn qui l'a entraîné. Une autre version peut échouer au chargement (AttributeError) ou donner des résultats différents. Pour la même raison, la CI entraîne le modèle avec scikit-learn 1.5.
