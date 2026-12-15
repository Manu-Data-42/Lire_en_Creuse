# Page « Accueil » · responsable : Fatiha
import pandas as pd
import streamlit as st

from commun import charger_livres, url_couverture
from commun import charger_livres, charger_moteur, url_couverture
from recommanded import fiveneighbors

# ------------------------------------------------------------------
# Le bandeau d'en-tête (aux couleurs du logo)
# ------------------------------------------------------------------
def bandeau():
    st.markdown("""
    <div style="background: linear-gradient(135deg, #4FD1C5 0%, #5B7DBA 55%, #A78BFA 100%);
                border-radius: 24px; padding: 40px 44px; margin-bottom: 28px;">
        <div style="color: white; font-size: 2.6rem; font-weight: 700; line-height: 1.2;">
            Votre prochaine lecture vous attend
        </div>
    </div>
    """, unsafe_allow_html=True)

def style_recherche():
    """Agrandit la barre de recherche de la page d'accueil."""
    st.markdown("""
    <style>
    div[data-baseweb="select"] > div {
        min-height: 64px;
        font-size: 1.2rem;
        border: 2px solid #5B7DBA;
        border-radius: 16px;
        box-shadow: 0 4px 14px rgba(91, 125, 186, 0.15);
    }
    </style>
    """, unsafe_allow_html=True)
# ------------------------------------------------------------------
# Les cartes de livres
# ------------------------------------------------------------------
def fiche_livre(livre):
    """Grande carte : le livre choisi par le lecteur."""
    with st.container(border=True):
        col_image, col_texte = st.columns([1, 4])
        with col_image:
            st.image(url_couverture(livre["cover_id"]), width=150)
        with col_texte:
            st.subheader(livre["titre"])
            annee = livre["annee_premiere_publication_clean"]
            st.write(f"**{livre['auteur_1']}** · {'' if pd.isna(annee) else int(annee)} · {str(livre['Thème']).capitalize()}")

            note = livre["moy_pondere"]
            if pd.notna(note):
                st.markdown(f"⭐ {note:.1f} / 5")

            resume = livre["resume"]
            st.write(resume if isinstance(resume, str) else "Pas de résumé disponible.")

def petite_carte(livre, match=None):
    """Petite carte : couverture, titre, auteur, note ; détails dans un popover."""
    with st.container(border=True):
                # Couverture : même hauteur pour toutes les cartes (recadrée si besoin)
        st.markdown(
            f'<img src="{url_couverture(livre["cover_id"])}" '
            f'style="width:100%; height:260px; object-fit:cover; border-radius:12px;">',
            unsafe_allow_html=True)

        # Titre : toujours 2 lignes de hauteur (coupé avec « … » s'il est trop long)
        st.markdown(
            f'<div style="height:3em; overflow:hidden; font-weight:600; line-height:1.5em;'
            f' display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical;">'
            f'{livre["titre"]}</div>',
            unsafe_allow_html=True)
        st.caption(livre["auteur_1"] if isinstance(livre["auteur_1"], str) else "")

        note = livre["moy_pondere"]
        if pd.notna(note):
            st.markdown(f"⭐ {note:.1f} / 5")
        
        if match is not None:
            st.caption(f"🎯 Ressemblance : {match:.0f} %")

        with st.popover("En savoir plus", use_container_width=True):
            st.markdown(f"**{livre['titre']}**")
            annee = livre["annee_premiere_publication_clean"]
            st.caption(f"{livre['auteur_1']} · {'' if pd.isna(annee) else int(annee)} · {str(livre['Thème']).capitalize()}")
            resume = livre["resume"]
            st.write(resume if isinstance(resume, str) else "Pas de résumé disponible.")


# ------------------------------------------------------------------
# « Surprenez-moi ! » : choisit un livre au hasard dans la recherche
# ------------------------------------------------------------------
def livre_au_hasard(titres):
    st.session_state["recherche"] = titres.sample(1).iloc[0]
    st.session_state["theme"] = None

def choisir_theme(theme):
    """Clic sur un thème : on l'affiche (ou on le désélectionne s'il l'était déjà)."""
    if st.session_state.get("theme") == theme:
        st.session_state["theme"] = None
    else:
        st.session_state["theme"] = theme
        st.session_state["recherche"] = None   # on vide la recherche pour afficher le thème    


# ------------------------------------------------------------------
# La page
# ------------------------------------------------------------------
def afficher():
    livres = charger_livres()
    titres = pd.Series(sorted(livres["titre"].unique()))

    bandeau()

      # 1. Recherche + bouton surprise
    style_recherche()
    st.markdown("### 🔎 Quel livre avez-vous aimé ?")
    col_recherche, col_hasard = st.columns([4, 1], vertical_alignment="center")
    with col_recherche:
        titre = st.selectbox("Un livre que vous avez aimé :", titres, index=None,
                             placeholder="Tapez un titre, par exemple Misery",
                             key="recherche", label_visibility="collapsed")
    with col_hasard:
        st.button("🎲 Surprenez-moi !", on_click=livre_au_hasard, args=(titres,),
                  use_container_width=True)

    # 2. Les thèmes en étiquettes cliquables
       # 2. Les thèmes : 5 boutons sur toute la largeur
    st.write("Ou explorez un thème :")
    themes = sorted(livres["Thème"].dropna().unique())
    theme = st.session_state.get("theme")
    for col, t in zip(st.columns(len(themes)), themes):
        with col:
            st.button(t.capitalize(), key=f"bouton_{t}",
                      on_click=choisir_theme, args=(t,),
                      type="primary" if t == theme else "secondary",
                      use_container_width=True)

    # 3. Ce qui s'affiche en dessous
    if titre:
        livre = livres[livres["titre"] == titre].iloc[0]
        fiche_livre(livre)

        # Les 5 suggestions du moteur
        base, knn, X = charger_moteur()
        recos, idx = fiveneighbors(titre, base, knn, X)

        st.subheader("Nos 5 suggestions pour vous")
        for col, (_, reco) in zip(st.columns(5), recos.iterrows()):
            with col:
                petite_carte(base.loc[reco["indices"]], match=reco["match%"])

        # Dans le même rayon (groupe KMeans), en évitant les 5 déjà proposés
        rayon = base.loc[idx, "cluster"]
        deja_vus = [idx] + recos["indices"].tolist()
        meme_rayon = (base[(base["cluster"] == rayon) & (~base.index.isin(deja_vus))]
                      .sort_values("moy_pondere", ascending=False).head(5))

        if not meme_rayon.empty:
            st.subheader("Dans le même rayon")
            st.caption(f"D'autres lecteurs de ce rayon ont apprécié… ({(base['cluster'] == rayon).sum()} livres dans ce rayon)")
            for col, (_, livre_rayon) in zip(st.columns(5), meme_rayon.iterrows()):
                with col:
                    petite_carte(livre_rayon)

    elif theme:
        st.subheader(f"Les coups de cœur des lecteurs · {theme.capitalize()}")
        meilleurs = (livres[livres["Thème"] == theme]
                     .sort_values("moy_pondere", ascending=False).head(5))
        for col, (_, livre) in zip(st.columns(5), meilleurs.iterrows()):
            with col:
                petite_carte(livre)
