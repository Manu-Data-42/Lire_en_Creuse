# Connexion des utilisateurs · partagée par l'espace pro et l'espace lecteur
# Les comptes sont dans data/accounts.csv : comptes de DÉMONSTRATION uniquement,
# jamais de vrais mots de passe dans ce fichier.
from pathlib import Path

import pandas as pd
import streamlit as st

COMPTES = Path(__file__).parent / "data" / "accounts.csv"

CSS_CONNEXION = """
<style>
.st-key-carte_connexion {
    background: #FFFFFF;
    border: 1px solid #DCE4F2;
    border-radius: 24px;
    padding: 1.5rem 1.75rem;
}
.st-key-carte_connexion button[kind="primaryFormSubmit"],
.st-key-carte_connexion button[data-testid="stBaseButton-primaryFormSubmit"] {
    min-height: 52px;
    background: #3E5A94;
    border: none;
    font-weight: 700;
}
</style>
"""


@st.cache_data
def charger_comptes():
    return pd.read_csv(COMPTES, dtype=str)


def utilisateur():
    # renvoie l'utilisateur connecté (un dictionnaire) ou None
    return st.session_state.get("utilisateur")


def est_connecte(role):
    compte = utilisateur()
    return compte is not None and compte["role"] == role


def verifier(identifiant, mot_de_passe, role):
    comptes = charger_comptes()
    ligne = comptes[(comptes["identifiant"] == identifiant.strip())
                    & (comptes["mot_de_passe"] == mot_de_passe)
                    & (comptes["role"] == role)]
    if ligne.empty:
        return None
    return ligne.iloc[0].to_dict()


def formulaire_connexion(role, titre, texte, aide):
    # la carte de connexion, centrée comme sur la maquette
    st.markdown(CSS_CONNEXION, unsafe_allow_html=True)
    _, milieu, _ = st.columns([1, 1.4, 1])
    with milieu:
        with st.container(key="carte_connexion"):
            st.subheader(titre)
            st.write(texte)
            with st.form(f"connexion_{role}", border=False):
                identifiant = st.text_input("Nom d'utilisateur")
                mot_de_passe = st.text_input("Mot de passe", type="password")
                envoye = st.form_submit_button("Se connecter", type="primary",
                                               use_container_width=True)
            if envoye:
                compte = verifier(identifiant, mot_de_passe, role)
                if compte:
                    st.session_state["utilisateur"] = compte
                    st.rerun()
                else:
                    st.error("Nom d'utilisateur ou mot de passe incorrect.")
            st.caption(aide)


def bouton_deconnexion(cle):
    if st.button("Se déconnecter", key=cle, type="secondary"):
        st.session_state.pop("utilisateur", None)
        st.rerun()
