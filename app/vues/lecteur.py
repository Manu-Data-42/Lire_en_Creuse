# Page « Mon espace lecteur » · responsable : Fatiha
# Connexion, puis deux onglets : coups de cœur et liste à lire, et des suggestions « Rien que pour vous »
from html import escape

import pandas as pd
import streamlit as st

from commun import COUVERTURE_PAR_DEFAUT, charger_livres, charger_moteur, titre_affiche, url_couverture
from connexion import bouton_deconnexion, est_connecte, formulaire_connexion, utilisateur
from listes import A_LIRE, COEUR, basculer, livres_de
from recommanded import fiveneighbors
from vues.accueil import carte_suggestion

NB_PAR_RANGEE = 4

CSS = """
<style>
.st-key-pour_vous {
    border-radius: 24px; padding: 1.8rem 2.2rem; margin-top: 1.5rem;
    background: linear-gradient(135deg, #2A8F87 0%, #3E5A94 55%, #7A5BD6 100%);
}
.st-key-pour_vous h3, .st-key-pour_vous p { color: #FFFFFF; margin: 0; padding: 0; }
.st-key-pour_vous button { background: #FFFFFF; border: none; min-height: 52px; }
.st-key-pour_vous button p { color: #2B3F6B !important; font-weight: 700; }
.st-key-pour_vous button:hover { background: #EEF3FB; }
</style>
"""


def html(code):
    st.markdown(code, unsafe_allow_html=True)


# ------------------------------------------------------------------
# Les actions des boutons
# ------------------------------------------------------------------
def livres_proches(titre):
    """« Livres proches » : on ouvre l'Accueil avec ce livre déjà cherché."""
    st.session_state["mode_recherche"] = "Titre"
    st.session_state["recherche"] = titre
    st.session_state["theme"] = None
    st.session_state["aller_a"] = "Accueil"


def retirer(liste, work_id):
    basculer(utilisateur()["identifiant"], liste, work_id)


def montrer_suggestions():
    st.session_state["voir_suggestions"] = not st.session_state.get("voir_suggestions", False)


# ------------------------------------------------------------------
# Les blocs de la page
# ------------------------------------------------------------------
def carte_liste(livre, liste):
    """Une carte : couverture, titre, auteur, « Livres proches » et « Retirer »."""
    auteur = escape(livre["auteur_1"]) if isinstance(livre["auteur_1"], str) else ""
    with st.container(border=True):
        html(f"""
        <img class="couverture livre" loading="lazy" onload="this.classList.remove(this.classList[0])" src="{url_couverture(livre["cover_id"])}" alt=""
             onerror="this.src='{COUVERTURE_PAR_DEFAUT}'"
             style="width:100%; aspect-ratio:2/3; object-fit:cover; border-radius:12px; display:block;">
        <div style="height:2.8em; overflow:hidden; font-weight:700; font-size:1.02rem; line-height:1.4em; margin-top:10px;
                    display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical;">{escape(titre_affiche(livre))}</div>
        <div style="font-size:0.92rem; color:#4A5F8C; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{auteur}&nbsp;</div>
        """)
        st.button("Livres proches", key=f"proches_{liste}_{livre['work_id']}", icon=":material/auto_awesome:",
                  use_container_width=True, on_click=livres_proches, args=(livre["titre"],))
        st.button("Retirer", key=f"retirer_{liste}_{livre['work_id']}", type="tertiary",
                  icon=":material/heart_minus:" if liste == COEUR else ":material/bookmark_remove:",
                  use_container_width=True, on_click=retirer, args=(liste, livre["work_id"]))


def grille(livres, liste, message_vide):
    if livres.empty:
        st.info(message_vide)
        return
    for debut in range(0, len(livres), NB_PAR_RANGEE):
        colonnes = st.columns(NB_PAR_RANGEE)
        for col, (_, livre) in zip(colonnes, livres.iloc[debut:debut + NB_PAR_RANGEE].iterrows()):
            with col:
                carte_liste(livre, liste)


def rien_que_pour_vous(coups_de_coeur, deja_listes):
    """Bandeau + 5 livres proches de l'ensemble des coups de cœur."""
    with st.container(key="pour_vous"):
        texte, bouton = st.columns([3, 1.2], vertical_alignment="center")
        with texte:
            html("<h3>Rien que pour vous</h3>"
                 "<p>Des livres proches de l'ensemble de vos coups de cœur.</p>")
        with bouton:
            ouvert = st.session_state.get("voir_suggestions", False)
            st.button("Masquer mes suggestions" if ouvert else "Voir mes suggestions",
                      key="bouton_suggestions", on_click=montrer_suggestions,
                      use_container_width=True, disabled=coups_de_coeur.empty)

    if coups_de_coeur.empty or not st.session_state.get("voir_suggestions", False):
        return

    # chaque coup de cœur propose 5 livres ; on additionne les % de ressemblance
    # pour garder ceux qui sont proches de plusieurs coups de cœur à la fois
    base, knn, X = charger_moteur()
    scores = {}
    for titre in coups_de_coeur["titre"]:
        recos, _ = fiveneighbors(titre, base, knn, X)
        for _, reco in recos.iterrows():
            if reco["work_id"] not in deja_listes:
                scores[reco["indices"]] = scores.get(reco["indices"], 0) + reco["match%"]
    meilleurs = sorted(scores, key=scores.get, reverse=True)[:5]

    st.write("")
    for col, indice in zip(st.columns(5), meilleurs):
        with col:
            carte_suggestion(base.loc[indice], contexte="pour_vous")


# ------------------------------------------------------------------
# La page
# ------------------------------------------------------------------
def afficher():
    if not est_connecte("lecteur"):
        formulaire_connexion(
            "lecteur", "Mon espace lecteur",
            "Connectez-vous pour garder vos coups de cœur et votre liste à lire.",
            "Pas encore de compte ? Créez-le en un instant dans l'onglet « Créer mon compte ».",
            inscription=True,
        )
        return

    html(CSS)
    compte = utilisateur()
    livres = charger_livres().set_index("work_id", drop=False)

    # en-tête : bonjour à gauche, déconnexion à droite
    gauche, droite = st.columns([4, 1], vertical_alignment="bottom")
    with gauche:
        st.caption("MON ESPACE LECTEUR")
        st.title(f"Bonjour {compte['prenom']}")
        st.write("Retrouvez les livres que vous avez aimés et ceux que vous voulez lire.")
    with droite:
        bouton_deconnexion("deconnexion_lecteur")

    ids_coeur = [w for w in livres_de(compte["identifiant"], COEUR) if w in livres.index]
    ids_lire = [w for w in livres_de(compte["identifiant"], A_LIRE) if w in livres.index]
    coups_de_coeur, a_lire = livres.loc[ids_coeur], livres.loc[ids_lire]

    onglet_coeur, onglet_lire = st.tabs([f"Mes coups de cœur ({len(coups_de_coeur)})",
                                         f"Ma liste à lire ({len(a_lire)})"])
    with onglet_coeur:
        grille(coups_de_coeur, COEUR,
               "Pas encore de coup de cœur. Sur l'Accueil, cliquez sur « J'aime » sous un livre.")
    with onglet_lire:
        grille(a_lire, A_LIRE,
               "Votre liste est vide. Sur l'Accueil, cliquez sur « À lire » sous un livre.")

    rien_que_pour_vous(coups_de_coeur, set(ids_coeur) | set(ids_lire))
