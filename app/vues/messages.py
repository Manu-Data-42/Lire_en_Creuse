# Bloc « Messages des lecteurs » de l'espace professionnel · responsable : Fatiha
# Lit data/messages.csv (rempli par la page « Nous contacter ») et permet de traiter chaque message.
# Lit aussi data/questionnaire.csv pour résumer les avis des lecteurs.
import hashlib
from html import escape
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import streamlit as st

from connexion import utilisateur

DATA = Path(__file__).parent.parent / "data"
MESSAGES = DATA / "messages.csv"
QUESTIONNAIRE = DATA / "questionnaire.csv"
A_TRAITER, TRAITE = "à traiter", "traité"


# ------------------------------------------------------------------
# Lecture et écriture des messages
# ------------------------------------------------------------------
def charger_messages():
    """Les messages, du plus récent au plus ancien. Les colonnes de suivi sont ajoutées si besoin."""
    if not MESSAGES.exists():
        return pd.DataFrame()
    messages = pd.read_csv(MESSAGES, dtype=str).fillna("")
    for colonne in ["statut", "traite_par", "note"]:
        if colonne not in messages.columns:
            messages[colonne] = ""
    messages.loc[messages["statut"] == "", "statut"] = A_TRAITER
    # un identifiant stable pour chaque message (ne change pas si on en supprime un autre)
    messages["cle"] = (messages["date"] + messages["email"] + messages["message"]).map(
        lambda texte: hashlib.md5(texte.encode()).hexdigest()[:10])
    return messages


def enregistrer(messages):
    messages.drop(columns="cle").to_csv(MESSAGES, index=False)


def nb_a_traiter():
    messages = charger_messages()
    return 0 if messages.empty else int((messages["statut"] == A_TRAITER).sum())


# ------------------------------------------------------------------
# Les actions des boutons (chaque message est retrouvé par sa clé)
# ------------------------------------------------------------------
def modifier(cle, **valeurs):
    messages = charger_messages()
    ligne = messages["cle"] == cle
    for colonne, valeur in valeurs.items():
        messages.loc[ligne, colonne] = valeur
    enregistrer(messages)


def changer_statut(cle, statut):
    modifier(cle, statut=statut, traite_par=utilisateur()["identifiant"] if statut == TRAITE else "")


def garder_note(cle):
    modifier(cle, note=st.session_state[f"note_{cle}"])


def supprimer(cle):
    messages = charger_messages()
    enregistrer(messages[messages["cle"] != cle])


# ------------------------------------------------------------------
# Affichage
# ------------------------------------------------------------------
def carte_message(message):
    cle = message["cle"]
    traite = message["statut"] == TRAITE
    with st.container(border=True):
        haut, statut = st.columns([4, 1], vertical_alignment="center")
        haut.markdown(f"**{escape(message['sujet'])}** · {escape(message['nom'])} · "
                      f"<span style='color:#4A5F8C'>{escape(message['date'])} · {escape(message['mediatheque'])}</span>",
                      unsafe_allow_html=True)
        statut.markdown(
            f"<div style='text-align:right'><span style='padding:3px 10px;border-radius:999px;font-size:.8rem;"
            f"font-weight:700;background:{'#DDF4F1' if traite else '#FDEBD3'};"
            f"color:{'#1F6F69' if traite else '#9A5B00'}'>"
            f"{'Traité' + (' par ' + escape(message['traite_par']) if message['traite_par'] else '') if traite else 'À traiter'}"
            f"</span></div>", unsafe_allow_html=True)

        st.write(message["message"])

        sujet_mail = quote(f"Réponse à votre message · Réseau Lire en Creuse ({message['sujet']})")
        st.markdown(f"📧 [{escape(message['email'])}](mailto:{message['email']}?subject={sujet_mail}) "
                    f"· cliquez pour répondre par e-mail")

        st.text_input("Note interne (visible seulement par l'équipe)", value=message["note"],
                      key=f"note_{cle}", placeholder="ex. livre commandé, rappelé le 18/12…",
                      on_change=garder_note, args=(cle,))

        b1, b2, _ = st.columns([1.3, 1, 2])
        if traite:
            b1.button("Remettre à traiter", key=f"rouvrir_{cle}", icon=":material/undo:",
                      on_click=changer_statut, args=(cle, A_TRAITER), use_container_width=True)
        else:
            b1.button("Marquer comme traité", key=f"traiter_{cle}", icon=":material/check:", type="primary",
                      on_click=changer_statut, args=(cle, TRAITE), use_container_width=True)
        b2.button("Supprimer", key=f"suppr_{cle}", icon=":material/delete:", type="tertiary",
                  on_click=supprimer, args=(cle,), use_container_width=True)


def avis_lecteurs():
    """Résumé du questionnaire « Le service vous a aidé ? »."""
    if not QUESTIONNAIRE.exists():
        st.caption("Pas encore de réponse au questionnaire de satisfaction.")
        return
    avis = pd.read_csv(QUESTIONNAIRE, dtype=str).fillna("")
    st.markdown(f"**Avis des lecteurs** · {len(avis)} réponse(s) au questionnaire")
    cols = st.columns(3)
    for col, reponse in zip(cols, ["Oui", "Un peu", "Non"]):
        col.metric(f"« {reponse} »", int((avis["aide"] == reponse).sum()))
    genres = avis["genres"].str.split(r" \| ").explode()
    genres = genres[genres != ""].value_counts()
    if not genres.empty:
        st.caption("Livres que les lecteurs aimeraient voir plus : "
                   + " · ".join(f"{g} ({n})" for g, n in genres.items()))


def afficher():
    avis_lecteurs()
    st.divider()

    messages = charger_messages()
    if messages.empty:
        st.info("Aucun message pour l'instant.")
        return

    filtre = st.segmented_control("Afficher", ["À traiter", "Traités", "Tous"], default="À traiter",
                                  key="filtre_messages")
    if filtre == "À traiter":
        choix = messages[messages["statut"] == A_TRAITER]
    elif filtre == "Traités":
        choix = messages[messages["statut"] == TRAITE]
    else:
        choix = messages

    if choix.empty:
        st.success("Tous les messages sont traités. 🎉" if filtre == "À traiter" else "Aucun message ici.")
    for _, message in choix.iloc[::-1].iterrows():   # les plus récents en premier
        carte_message(message)
