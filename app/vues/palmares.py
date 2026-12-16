# Bloc « Ce que nos lecteurs inscrits aiment » de l'espace professionnel · responsable : Fatiha
# Top des livres les plus mis en coups de cœur et en liste à lire par les lecteurs du site.
# Source : data/listes_lecteurs.csv (et non Open Library).
from html import escape

import pandas as pd
import streamlit as st

from commun import COUVERTURE_PAR_DEFAUT, titre_affiche, url_couverture
from listes import A_LIRE, COEUR, toutes_les_listes

NB_TOP = 10


def classement(listes, livres, liste):
    """Les livres d'une liste, classés par nombre de lecteurs, avec leurs infos."""
    choix = listes[listes["liste"] == liste]
    compte = (choix.groupby("work_id")["identifiant"].nunique()
              .rename("nb").reset_index()
              .merge(livres[["work_id", "titre", "titre_fr", "auteur_1", "cover_id"]], on="work_id"))
    return compte.sort_values(["nb", "titre"], ascending=[False, True]).head(NB_TOP)


def liste_classee(top, icone, couleur, mot):
    if top.empty:
        st.caption("Pas encore de livre ici pour ce thème.")
        return
    lignes = ""
    for rang, (_, livre) in enumerate(top.iterrows(), start=1):
        auteur = escape(livre["auteur_1"]) if isinstance(livre["auteur_1"], str) else ""
        lignes += f"""
<div style="display:flex; align-items:center; gap:12px; padding:8px 0; border-bottom:1px solid #DCE4F2;">
  <span style="flex:0 0 28px; font-weight:700; font-size:1.1rem; color:{couleur}; text-align:center;">{rang}</span>
  <img class="couverture livre" loading="lazy" onload="this.classList.remove(this.classList[0])" src="{url_couverture(livre['cover_id'], 'S')}" onerror="this.src='{COUVERTURE_PAR_DEFAUT}'" alt=""
       style="width:34px; aspect-ratio:2/3; object-fit:cover; border-radius:5px; flex:0 0 auto;">
  <div style="min-width:0; flex:1;">
    <div style="font-weight:700; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{escape(titre_affiche(livre))}</div>
    <div style="font-size:.88rem; color:#4A5F8C; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{auteur}</div>
  </div>
  <span style="flex:0 0 auto; font-weight:700; color:{couleur};">{icone} {livre['nb']} {mot}{'s' if livre['nb'] > 1 else ''}</span>
</div>"""
    st.markdown(lignes, unsafe_allow_html=True)


def afficher(livres, carte):
    """livres : le catalogue (déjà filtré par thème) ; carte : la fonction de cadre de la page."""
    listes = toutes_les_listes()
    listes = listes[listes["work_id"].isin(livres["work_id"])]

    nb_lecteurs = listes["identifiant"].nunique()
    st.caption(f"Source : les listes des {nb_lecteurs} lecteur{'s' if nb_lecteurs > 1 else ''} inscrit"
               f"{'s' if nb_lecteurs > 1 else ''} sur le site (et non Open Library).")

    gauche, droite = st.columns(2, gap="large")
    with gauche:
        with carte("top_coeur"):
            st.markdown(f"**Top {NB_TOP} des coups de cœur**")
            liste_classee(classement(listes, livres, COEUR), "♥", "#6A4BC4", "lecteur")
    with droite:
        with carte("top_a_lire"):
            st.markdown(f"**Top {NB_TOP} des envies de lecture**")
            liste_classee(classement(listes, livres, A_LIRE), "🔖", "#3E5A94", "lecteur")
