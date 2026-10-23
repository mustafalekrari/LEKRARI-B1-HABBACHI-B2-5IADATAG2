# TP4 — tests approfondis et qualité

Le TP4 protège le contrat de l'API et ajoute un verdict d'abstention sans
modifier le pipeline d'entraînement. L'API refuse les textes vides, les champs
invalides et les textes de plus de 2 000 caractères avec un 422 structuré.
`api/model.py` transforme les étiquettes du TP2 en `POSITIVE`/`NEGATIVE` et
renvoie `INDETERMINE` sous le seuil `SEUIL_ABSTENTION = 0.60`.

## Mesures et contrôles

Le jeu d'or (`data/jeu_or.csv`) contient 20 avis créés pour cette vérification,
avec des cas difficiles (négation, ironie et avis mitigés). Il n'est pas utilisé
pour entraîner le modèle. Les erreurs annotées sont distinguées des erreurs
franches par `src/bilan_jeu_or.py`.

`tests/test_api.py` vérifie les limites et les propriétés de saisie;
`tests/test_integration.py` vérifie la disponibilité du modèle, l'abstention,
les erreurs internes et les routes exécutées avec `TestClient`. Les mesures
réelles de couverture, lint et typage sont celles obtenues par :

```powershell
python src/courbe_seuil.py
python src/bilan_jeu_or.py
python -m pytest -q --cov=api --cov-report=term-missing --cov-fail-under=95
ruff check .
mypy api
```

Sur le jeu de test TP2, le seuil 0,50 répond aux 58 avis avec une exactitude de
0,879 et 7 erreurs; à 0,60, il répond à 28 avis (48,3 %), sans erreur, et en
redirige 30 vers un humain. Le jeu d'or donne 5 verdicts attendus, 15
abstentions et aucune erreur automatique; trois cas que le classifieur brut
classe mal sont ainsi retenus pour examen humain. La couverture API mesurée est
de 98,7 %. La suite complète compte 103 tests réussis.

La CI rejoue ces contrôles après chaque push. Ruff et mypy sont également
installés dans le crochet pre-commit local.
