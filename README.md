# sentiment-app : dépôt du binôme

Application fil rouge du cours *Développement et déploiement d'applications intelligentes*.
Ce dépôt grandit chaque semaine ; la semaine 1 met en place le cadrage et l'environnement.

## Installation (3 commandes)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Vérifier son installation

```bash
python scripts/check_setup.py    # diagnostic lisible : versions, dossiers, Git
pytest -q                        # mêmes vérifications sous forme de tests
```

La démarche complète de test, étape par étape, est dans `TESTS.md`.

## Structure

```text
sentiment-app/
├── README.md
├── TP1-ENONCE.md    # énoncé du TP de la semaine 1
├── TESTS.md         # démarche à suivre pour le test
├── requirements.txt
├── .gitignore
├── data/            # jeux de données (versionnés par DVC à partir de la semaine 7)
├── models/          # modèle entraîné (jamais dans Git), métriques versionnées
├── src/             # génération des données, entraînement, évaluation et prédiction
├── api/             # API FastAPI (TP3 et TP4)
├── ui/              # client API et interface Streamlit (TP5)
├── tests/           # pytest (environnement, modèle et interface)
├── scripts/         # utilitaires (check_setup, nouveau cas de cadrage)
└── docs/            # cadrage du TP1 et comptes rendus des TP2 à TP5
```

## TP2 et TP3 : modèle et API

Depuis la racine du dépôt, avec l'environnement virtuel activé :

```powershell
python src\make_demo.py
python src\train.py
python src\evaluate.py
```

Le jeu de démonstration et le modèle sont régénérables et restent hors de Git.
Seul `models/metrics.json`, la mesure de validation, est versionné. Pour
entraîner sur le jeu Allociné (téléchargé depuis Hugging Face) :

```powershell
python src\train.py --allocine
```

L'API se lance avec `uvicorn api.main:app --reload`; elle expose `/health`,
`/predict` et la documentation `/docs`.

## TP4 et TP5 : qualité et interface

Installez les outils de développement puis contrôlez le contrat, la couverture,
le typage et le style :

```powershell
pip install -r requirements-dev.txt
python -m pytest -q --cov=api --cov-report=term-missing --cov-fail-under=95
ruff check .
mypy api
pre-commit install
```

Le seuil d'abstention de 60 % renvoie `INDETERMINE` quand le modèle hésite.
Le jeu d'or distinct des données d'entraînement est dans `data/jeu_or.csv`;
les scripts `src/courbe_seuil.py` et `src/bilan_jeu_or.py` mesurent le compromis
et les erreurs connues.

Pour démarrer l'application, ouvrez deux terminaux :

```powershell
uvicorn api.main:app --reload
cd app
npm install
npm run dev
```

L'interface React/Vite appelle l'API sur `http://127.0.0.1:8000`, permet de
classer un avis ou un CSV contenant une colonne `text`, affiche le verdict,
la confiance et le résumé, puis télécharge les résultats. L'adresse API peut
être définie via `VITE_API_URL` dans l'environnement React.

## Membres du binôme

| Rôle | Nom | Identifiant GitHub | Courriel | Contribution |
| --- | --- | --- | --- | --- |
| Membre A | Mustapha LEKRARI | @mustafalekrari | mustafalekrari@gmail.com | Initialisation du dépôt, structure et fiches de cadrage |
| Membre B | Yazid HABBACHI | @yazid-cr | yazid.habbachi@gmail.com | TP1 : cadrage et installation ; TP2 et TP3 : modèle, tests et interface |
