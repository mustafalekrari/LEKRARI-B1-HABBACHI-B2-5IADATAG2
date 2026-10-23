"""Interface Streamlit du client de l'API de sentiment."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ui import client

st.set_page_config(page_title="Analyse de sentiment")
st.title("Analyse de sentiment des avis")

session = client.creer_session()
etat = client.sante(session)
if etat.ok:
    st.caption(f"API prête : {etat.message}")
else:
    st.error(etat.message)

onglet_avis, onglet_lot = st.tabs(["Un avis", "Un fichier d'avis"])

with onglet_avis:
    texte = st.text_area("Avis client")
    if st.button("Analyser", type="primary"):
        resultat = client.predire(session, texte)
        if resultat.ok and resultat.label is not None and resultat.score is not None:
            st.metric(client.VERDICTS[resultat.label], f"{resultat.score:.0%}")
            if resultat.label == "INDETERMINE":
                st.info(
                    "La confiance est sous le seuil d'abstention : "
                    "un humain doit trancher."
                )
        elif resultat.message == client.REFUS:
            st.warning(resultat.message)
        else:
            st.error(resultat.message)

with onglet_lot:
    fichier = st.file_uploader("Fichier CSV avec une colonne text", type=["csv"])
    if fichier is not None:
        try:
            avis = pd.read_csv(fichier)
        except (pd.errors.ParserError, UnicodeDecodeError) as error:
            st.error(f"Impossible de lire le CSV : {error}")
        else:
            if "text" not in avis.columns:
                st.error("Colonne text absente du fichier.")
            else:
                reponses = client.predire_lot(
                    session,
                    avis["text"].astype(str).tolist(),
                )
                avis["verdict"] = [
                    client.VERDICTS[response.label]
                    if response.ok and response.label is not None
                    else response.message
                    for response in reponses
                ]
                avis["confiance"] = [response.score for response in reponses]
                st.dataframe(avis, use_container_width=True)
                st.write(client.resumer(reponses))
                st.download_button(
                    "Télécharger les résultats",
                    avis.to_csv(index=False),
                    file_name="resultats.csv",
                    mime="text/csv",
                )

session.close()
