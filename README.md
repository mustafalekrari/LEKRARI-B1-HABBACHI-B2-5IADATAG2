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
├── app/             # API FastAPI (semaine 3)
├── ui/              # interface de démonstration Streamlit
├── tests/           # pytest (environnement, modèle et interface)
├── scripts/         # utilitaires (check_setup, nouveau cas de cadrage)
└── docs/            # cadrage du TP1, analyses des semaines 2 et 3
```

## TP2 et TP3 : modèle et démonstration

Depuis la racine du dépôt, avec l'environnement virtuel activé :

```powershell
python src\make_demo.py
python src\train.py
python src\evaluate.py
streamlit run ui\app.py
```

Le jeu de démonstration et le modèle sont régénérables et restent hors de Git.
Seul `models/metrics.json`, la mesure de validation, est versionné. Pour
entraîner sur le jeu Allociné (téléchargé depuis Hugging Face) :

```powershell
python src\train.py --allocine
```

L'interface permet de classer un avis, d'analyser un CSV contenant une colonne
`review`, puis de télécharger les résultats. Les prédictions incertaines
(confiance inférieure à 60 %) sont signalées pour une vérification humaine.

## Membres du binôme

| Rôle | Nom | Identifiant GitHub | Courriel | Contribution |
| --- | --- | --- | --- | --- |
| Membre A | Mustapha LEKRARI | @mustafalekrari | mustafalekrari@gmail.com | Initialisation du dépôt et mise en place de sa structure |
| Membre B | Yazid HABBACHI | @yazid-cr | yazid.habbachi@gmail.com | TP1 : cadrage et installation ; TP2 et TP3 : modèle, tests et interface |
