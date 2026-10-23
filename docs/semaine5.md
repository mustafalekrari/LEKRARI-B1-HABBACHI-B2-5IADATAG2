# TP5 — interface Streamlit

L'interface (`ui/app.py`) est un client de l'API et n'importe ni le modèle ni
`src.predict`. `ui/client.py` transforme les réponses HTTP en messages utilisables
par la page. L'adresse de l'API peut être déplacée via
`SENTIMENT_API_URL` ; par défaut, elle est `http://127.0.0.1:8000`.

## Réponses aux questions

1. **Pourquoi la page n'importe-t-elle pas le modèle ?** Elle communique avec
   `/predict`; l'entraînement et le chargement restent du ressort du service.
   Le modèle peut ainsi être remplacé sans modifier le client.
2. **Que montre-t-elle quand le modèle hésite ?** Le verdict `INDETERMINE`, son
   score et une consigne de vérification humaine. Cela rend visible l'incertitude
   au lieu de présenter une décision arbitraire comme certaine.
3. **Que voit l'utilisateur quand l'API tombe ?** Un message « API injoignable »
   qui indique de lancer `uvicorn api.main:app`; l'interface ne masque pas l'échec.

La page analyse un avis ou un CSV doté d'une colonne `text`, résume les trois
verdicts et permet de télécharger le tableau enrichi. Le client et la page sont
couverts par `tests/test_client.py` et `tests/test_interface.py`.
Le fichier `data/avis_exemple.csv` contient six avis; le résumé attendu est
`{'INDETERMINE': 1, 'NEGATIVE': 2, 'POSITIVE': 3}`.

## Lancement

Dans deux terminaux, depuis la racine du dépôt :

```powershell
uvicorn api.main:app --reload
streamlit run ui/app.py
```
