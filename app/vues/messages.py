# Bloc « Messages des lecteurs » de l'espace professionnel · responsable : Fatiha
# Lit data/messages.csv (rempli par la page « Nous contacter ») et permet de traiter chaque message.
# Lit aussi data/questionnaire.csv pour résumer les avis des lecteurs.
import hashlib
from html import escape
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import plotly.graph_objects as go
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
    st.markdown(f"<div class='entete-bloc'><span class='pastille-bloc' style='background:#EEE8FD;'>⭐</span>"
                f"<div><b>Avis des lecteurs sur l’outil</b><br><span class='sous-bloc'>{len(avis)} réponse(s) au "
                f"questionnaire « Le service vous a aidé ? »</span></div></div>", unsafe_allow_html=True)
    reponses = ["Oui", "Un peu", "Non"]
    nombres = [int((avis["aide"] == r).sum()) for r in reponses]
    col_anneau, col_chiffres = st.columns([1, 1.4], vertical_alignment="center")
    with col_anneau:
        # Anneau : la part de chaque réponse, le total au centre
        fig = go.Figure(go.Pie(labels=[f"« {r} »" for r in reponses], values=nombres, hole=0.62, sort=False,
                               marker=dict(colors=["#2A8F87", "#F5B83D", "#FF7A5C"], line=dict(color="#FFFFFF", width=3)),
                               textinfo="none", hovertemplate="%{label} : %{value} réponse(s)<extra></extra>"))
        fig.update_layout(height=220, margin=dict(l=0, r=0, t=0, b=0), showlegend=False,
                          paper_bgcolor="rgba(0,0,0,0)",
                          annotations=[dict(text=f"<b>{len(avis)}</b><br>avis", showarrow=False,
                                            font=dict(size=18, color="#1F2F5C"))])
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with col_chiffres:
        for r, n, c in zip(reponses, nombres, ["#2A8F87", "#D69A1F", "#FF7A5C"]):
            part = round(100 * n / len(avis)) if len(avis) else 0
            st.markdown(f"<div style='display:flex; align-items:center; gap:10px; margin:6px 0; font-size:1rem;'>"
                        f"<span style='width:14px; height:14px; border-radius:50%; background:{c};'></span>"
                        f"<span style='min-width:80px;'>« {r} »</span><b style='color:#1F2F5C;'>{n}</b>"
                        f"<span style='color:#4A5F8C;'>({part} %)</span></div>", unsafe_allow_html=True)
    genres = avis["genres"].str.split(r" \| ").explode()
    genres = genres[genres != ""].value_counts()
    if not genres.empty:
        st.caption("Livres que les lecteurs aimeraient voir plus : "
                   + " · ".join(f"{g} ({n})" for g, n in genres.items()))


STYLE_BLOCS = """<style>
.st-key-bloc_avis_lecteurs { background: #F6F2FF; border: 1px solid #E2D8FB; border-radius: 20px; padding: 18px 22px; }
.st-key-bloc_messages_lecteurs { background: #FFFFFF; border: 1px solid #E3E8F5; border-radius: 20px; padding: 18px 22px;
    margin-top: 1.2rem; }
.entete-bloc { display: flex; gap: 12px; align-items: center; margin-bottom: 6px; color: #1F2F5C; font-size: 1.1rem; }
.pastille-bloc { width: 42px; height: 42px; border-radius: 12px; display: flex; align-items: center;
    justify-content: center; font-size: 1.3rem; flex: none; }
.sous-bloc { font-size: .85rem; color: #4A5F8C; }
</style>"""


def afficher():
    st.markdown(STYLE_BLOCS, unsafe_allow_html=True)
    # Bloc 1 : l'avis des lecteurs sur l'outil (fond violet clair)
    with st.container(key="bloc_avis_lecteurs"):
        avis_lecteurs()

    # Bloc 2 : les messages à traiter (fond blanc)
    with st.container(key="bloc_messages_lecteurs"):
        messages = charger_messages()
        nb = 0 if messages.empty else int((messages["statut"] == A_TRAITER).sum())
        st.markdown(f"<div class='entete-bloc'><span class='pastille-bloc' style='background:#FFE9E3;'>✉️</span>"
                    f"<div><b>Messages reçus via « Nous contacter »</b><br><span class='sous-bloc'>{nb} message(s) à traiter · "
                    f"les plus récents en premier</span></div></div>", unsafe_allow_html=True)
        if messages.empty:
            st.info("Aucun message pour l'instant.")
            return
        liste_messages(messages)


def liste_messages(messages):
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
