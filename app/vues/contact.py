# Page « Nous contacter » · responsable : Fatiha
# Un formulaire de message et un petit questionnaire de satisfaction.
# Les réponses sont enregistrées dans data/ (non envoyé sur GitHub) : messages.csv et questionnaire.csv
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from vues.reseau import MEDIATHEQUES

DATA = Path(__file__).parent.parent / "data"
SUJETS = ["Une question", "Suggérer un livre", "Un avis sur le service", "Autre"]
GENRES = ["Romans", "Policiers", "Histoire", "Biographies", "Vie pratique", "Grands caractères"]

CSS = """
<style>
[class*="st-key-blanc_"] {
    background: #FFFFFF; border: 1px solid #DCE4F2; border-radius: 24px; padding: 1.4rem 1.6rem;
}
.st-key-venir {
    background: #EAF0FA; border-radius: 24px; padding: 1.4rem 1.6rem;
}
[class*="st-key-blanc_"] button[data-testid="stBaseButton-primaryFormSubmit"] {
    min-height: 52px; padding: 0 2rem; background: #3E5A94; border: none; font-weight: 700;
}
</style>
"""


def html(code):
    st.markdown(code, unsafe_allow_html=True)


def enregistrer(nom_fichier, ligne):
    """Ajoute une ligne au fichier CSV (le crée la première fois)."""
    fichier = DATA / nom_fichier
    pd.DataFrame([ligne]).to_csv(fichier, mode="a", index=False, header=not fichier.exists())


def aller_mediatheques():
    st.session_state["aller_a"] = "Nos médiathèques"


def formulaire_message():
    with st.container(key="blanc_message"):
        st.subheader("Votre message")
        with st.form("message", border=False):
            col_nom, col_mail = st.columns(2)
            nom = col_nom.text_input("Votre nom")
            mail = col_mail.text_input("Votre e-mail")
            sujet = st.pills("C'est à propos de…", SUJETS, default=SUJETS[0])
            mediatheque = st.selectbox("Votre médiathèque",
                                       ["Je ne sais pas"] + [m["nom"] for m in MEDIATHEQUES])
            message = st.text_area("Votre message", height=150)
            accord = st.checkbox("J'accepte que mes informations servent uniquement à répondre "
                                 "à ce message (voir « Confidentialité » en bas du menu).")
            envoye = st.form_submit_button("Envoyer", type="primary")

        if envoye:
            erreurs = []
            if not nom.strip():
                erreurs.append("votre nom")
            if "@" not in mail or "." not in mail:
                erreurs.append("un e-mail valide")
            if not message.strip():
                erreurs.append("votre message")
            if not accord:
                erreurs.append("votre accord pour l'utilisation de vos informations")
            if erreurs:
                st.error("Il manque " + ", ".join(erreurs) + ".")
            else:
                enregistrer("messages.csv", {
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"), "nom": nom.strip(),
                    "email": mail.strip(), "sujet": sujet or "Autre",
                    "mediatheque": mediatheque, "message": message.strip(),
                })
                st.success("Merci ! Votre message est bien envoyé. Une bibliothécaire du réseau vous répond.")


def questionnaire():
    with st.container(key="blanc_avis"):
        st.subheader("Le service vous a aidé ?")
        st.caption("Votre avis nous aide à l'améliorer.")
        with st.form("avis", border=False, clear_on_submit=True):
            aide = st.segmented_control("Le service vous a aidé ?", ["Oui", "Un peu", "Non"],
                                        label_visibility="collapsed")
            genres = st.pills("Quels livres aimeriez-vous voir plus ?", GENRES, selection_mode="multi")
            envoye = st.form_submit_button("Envoyer mon avis", type="primary", use_container_width=True)

        if envoye:
            if aide is None and not genres:
                st.warning("Choisissez au moins une réponse.")
            else:
                enregistrer("questionnaire.csv", {
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "aide": aide or "", "genres": " | ".join(genres),
                })
                st.success("Merci pour votre avis !")


def venez_nous_voir():
    with st.container(key="venir"):
        st.subheader("Ou venez nous voir")
        st.write("Cinq médiathèques vous accueillent près de chez vous.")
        # numéro fictif : plage 05 36 49 réservée par l'Arcep aux œuvres de fiction, attribuée à personne
        st.write("Téléphone : 05 36 49 23 00")
        st.button("Voir nos médiathèques et leurs horaires", type="tertiary",
                  icon=":material/arrow_forward:", on_click=aller_mediatheques, key="vers_mediatheques")


def afficher():
    html(CSS)
    st.caption("NOUS CONTACTER")
    st.title("Une question, une idée de lecture ?")
    st.write("Écrivez-nous : une bibliothécaire du réseau vous répond.")

    gauche, droite = st.columns([2, 1], gap="large")
    with gauche:
        formulaire_message()
    with droite:
        questionnaire()
        venez_nous_voir()
