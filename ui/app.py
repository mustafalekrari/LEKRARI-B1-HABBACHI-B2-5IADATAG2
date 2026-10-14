"""Interface Streamlit de démonstration du modèle de sentiment."""
from __future__ import annotations

from io import BytesIO

import pandas as pd
import streamlit as st

from helpers import charger_predicteur, classer, predire_lot, resumer

st.set_page_config(page_title="Priorisation des avis", page_icon="💬", layout="wide")
st.title("Priorisation des avis clients")
st.caption("Les avis négatifs remontent en tête ; les prédictions incertaines sont signalées.")


@st.cache_resource
def predicteur():
    return charger_predicteur()


try:
    predict = predicteur()
except FileNotFoundError as error:
    st.error(str(error))
    st.info("À la racine du dépôt, lancez `python src/train.py`.")
    st.stop()

onglet_avis, onglet_lot, onglet_aide = st.tabs(
    ["Un avis", "Un fichier CSV", "Comment ça marche"]
)

with onglet_avis:
    texte = st.text_area("Texte de l'avis", placeholder="Saisissez un avis client…")
    if st.button("Analyser l'avis", type="primary"):
        try:
            resultat = classer(texte, predict)
        except ValueError as error:
            st.warning(str(error))
        else:
            if resultat["incertain"]:
                st.warning(f"À vérifier par un agent (penche vers « {resultat['label']} »)")
            elif resultat["label"] == "negative":
                st.error("Avis négatif : à traiter en priorité")
            else:
                st.success("Avis positif")
            st.progress(float(resultat["score"]))
            st.caption(f"Confiance : {float(resultat['score']):.1%}")

with onglet_lot:
    fichier = st.file_uploader("Téléverser un fichier CSV", type=["csv"])
    if fichier is not None:
        try:
            source = pd.read_csv(BytesIO(fichier.getvalue()))
            resultat_lot = predire_lot(source, predict)
        except (KeyError, ValueError, pd.errors.ParserError, UnicodeDecodeError) as error:
            st.error(f"Impossible d'analyser le CSV : {error}")
        else:
            resume = resumer(resultat_lot)
            col_total, col_negatifs, col_verifier = st.columns(3)
            col_total.metric("Avis analysés", resume["total"])
            col_negatifs.metric(
                "Avis négatifs détectés",
                f"{resume['negatifs']} ({resume['part_negatifs']} %)",
            )
            col_verifier.metric("Cas à vérifier", resume["a_verifier"])
            st.bar_chart(resultat_lot["prediction"].value_counts())
            trie = resultat_lot.sort_values(
                ["prediction", "confiance"], ascending=[True, False]
            )
            st.dataframe(trie, use_container_width=True)
            st.download_button(
                "Télécharger les résultats",
                trie.to_csv(index=False).encode("utf-8"),
                file_name="avis_analyses.csv",
                mime="text/csv",
            )

with onglet_aide:
    st.subheader("Comment interpréter le résultat ?")
    st.markdown(
        "Le modèle est un classifieur de texte entraîné sur des avis étiquetés. "
        "Une confiance inférieure à 60 % déclenche une vérification humaine. "
        "Cette interface est une démonstration et ne remplace pas une décision métier."
    )
    st.caption(
        "La mesure du modèle et son seuil d'acceptation sont enregistrés dans "
        "models/metrics.json."
    )
