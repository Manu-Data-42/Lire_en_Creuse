# Page « Accueil » · responsable : Fatiha
import difflib
from datetime import date
from html import escape

import pandas as pd
import streamlit as st

from commun import (COUVERTURE_PAR_DEFAUT, charger_livres, charger_moteur,
                    nettoyer_resume, url_couverture, titre_affiche, titre_original,
                    resume_affiche, libelles_recherche)
from connexion import est_connecte, utilisateur
from listes import A_LIRE, COEUR, basculer, contient
from recommanded import fiveneighbors

# Nom affiché de chaque thème (la valeur dans les données reste en minuscules)
NOMS_THEMES = {"roman": "Romans", "policier": "Policiers", "histoire": "Histoire",
               "biographie": "Biographies", "pratique": "Vie pratique"}

# « Plus de couleur » : une couleur par thème (étiquettes du bandeau, liseré des cartes)
COULEURS_THEMES = {"roman": "#7A5BD6", "policier": "#3E5A94", "histoire": "#2A8F87",
                   "biographie": "#FF7A5C", "pratique": "#D69A1F"}
CORAIL, OR = "#FF7A5C", "#F5B83D"
ICONES_THEMES = {"roman": "📖", "policier": "🔍", "histoire": "🏛️", "biographie": "👤", "pratique": "🌿"}


# ------------------------------------------------------------------
# Petits morceaux d'HTML réutilisés
# ------------------------------------------------------------------
def html(code):
    st.markdown(code, unsafe_allow_html=True)


def image_couverture(livre, badge=None):
    """Couverture au format livre (2/3), avec un badge facultatif (ex. « 55 % proche »)."""
    pastille = ""
    if badge:
        pastille = (f'<span style="position:absolute; top:10px; left:10px; padding:4px 10px;'
                    f' border-radius:999px; background:{CORAIL}; color:#FFFFFF; font-size:13px;'
                    f' font-weight:700;">{badge}</span>')
    return (f'<div style="position:relative;">{pastille}'
            f'<img class="couverture livre" loading="lazy" onload="this.classList.remove(this.classList[0])" src="{url_couverture(livre["cover_id"])}" alt=""'
            f' onerror="this.src=\'{COUVERTURE_PAR_DEFAUT}\'"'
            f' style="width:100%; aspect-ratio:2/3; object-fit:cover; border-radius:12px; display:block;"></div>')


def accroche(texte, longueur=260):
    """Les premières lignes du résumé (le texte complet est au dos du livre)."""
    if len(texte) <= longueur:
        return texte
    return texte[:longueur].rsplit(" ", 1)[0] + "…"


def couverture_retournable(livre):
    """Couverture qu'on peut retourner : au dos, une 4e de couverture fabriquée avec nos données
    (résumé, année, pages, note pondérée, ISBN de l'édition française)."""
    i = infos(livre)
    resume, traduit = resume_affiche(livre)
    details = " · ".join(p for p in [
        i["theme"][:-1] if i["theme"].endswith("s") else i["theme"],
        f"1<sup>re</sup> publication {i['annee']}" if i["annee"] else "",
        f"{int(livre['nb_pages_median'])} pages" if pd.notna(livre.get("nb_pages_median")) else "",
    ] if p)
    note = ""
    if i["note"]:
        nb = livre.get("nb_notes")
        note = f'<span style="color:{OR}">★</span> {i["note"]} / 5'
        if pd.notna(nb):
            note += f" · {int(nb):,} notes".replace(",", " ")
    isbn = livre.get("isbn13_fr")
    isbn = f"ISBN {escape(str(isbn))}" if pd.notna(isbn) else ""
    mention = "<br><i>Résumé traduit automatiquement</i>" if traduit else ""
    return f"""
    <div class="livre-flip">
      <div class="flip-inner">
        <div class="flip-recto">{image_couverture(livre)}</div>
        <div class="flip-verso">
          <div class="verso-auteur">{i["auteur"]}</div>
          <div class="verso-titre">{i["titre"]}</div>
          <div class="verso-trait"></div>
          <div class="verso-resume">« {escape(resume)} »</div>
          <div class="verso-infos">{details}<br>{note}{mention}</div>
          <div class="verso-bas"><div class="verso-codebarre"></div><span>{isbn}</span>
            <span class="verso-reseau">Réseau Lire en Creuse</span></div>
        </div>
      </div>
      <details class="flip-bouton"><summary><span class="t1">↻ Retourner le livre</span><span class="t2">↻ Revoir la couverture</span></summary></details>
    </div>"""


def infos(livre):
    """Auteur, année, thème et note d'un livre, prêts à afficher."""
    annee = livre["annee_premiere_publication_clean"]
    note = livre["moy_pondere"]
    return {
        "titre": escape(titre_affiche(livre)),            # titre français s'il existe
        "titre_original": escape(titre_original(livre)),  # vide si identique
        "auteur": escape(livre["auteur_1"]) if isinstance(livre["auteur_1"], str) else "",
        "annee": "" if pd.isna(annee) else str(int(annee)),
        "theme": NOMS_THEMES.get(livre["Thème"], str(livre["Thème"]).capitalize()),
        "note": "" if pd.isna(note) else f"{note:.1f}".replace(".", ","),
    }


def ligne_original(i):
    """« Titre original : … » en petit, seulement si le titre affiché est la version française."""
    if not i["titre_original"]:
        return ""
    return (f'<div style="font-size:0.95rem; color:#4A5F8C; font-style:italic; margin-top:2px;">'
            f'Titre original : {i["titre_original"]}</div>')


def mention_traduction(traduit):
    return ('<div style="font-size:0.82rem; color:#4A5F8C; margin-top:6px;">'
            '🌐 Résumé traduit automatiquement</div>') if traduit else ""


def titre_section(titre, sous_titre):
    html(f'<div style="margin:32px 0 12px;">'
         f'<div style="font-size:1.6rem; font-weight:700; color:#2B3F6B;">{titre}</div>'
         f'<div style="font-size:1.05rem; color:#4A5F8C; margin-top:4px;">{sous_titre}</div></div>')


def changer_liste(liste, work_id, titre):
    """Clic sur « J'aime » ou « À lire » : ajoute ou retire le livre de la liste du lecteur."""
    if not est_connecte("lecteur"):
        st.toast("Connectez-vous dans « Mon espace lecteur » pour garder vos livres.", icon="🔒")
        return
    identifiant = utilisateur()["identifiant"]
    deja = contient(identifiant, liste, work_id)
    basculer(identifiant, liste, work_id)
    nom = "coups de cœur" if liste == COEUR else "liste à lire"
    st.toast(f"« {titre} » {'retiré de' if deja else 'ajouté à'} vos {nom}.")


def boutons_listes(livre, contexte, compact=True):
    """Deux boutons sous un livre : J'aime (coups de cœur) et À lire.
    Sur les petites cartes (compact), seulement les icônes ; le texte apparaît au survol."""
    work_id, titre = livre["work_id"], titre_affiche(livre)
    connecte = est_connecte("lecteur")
    identifiant = utilisateur()["identifiant"] if connecte else None
    aime = connecte and contient(identifiant, COEUR, work_id)
    a_lire = connecte and contient(identifiant, A_LIRE, work_id)
    # (le conteneur nommé « listes_… » permet au CSS de garder les 2 boutons côte à côte sur téléphone)
    with st.container(key=f"listes_{contexte}_{work_id}"):
        col_coeur, col_lire = st.columns(2, gap="small")
    col_coeur.button("" if compact else "J'aime", key=f"coeur_{contexte}_{work_id}",
                     icon=":material/favorite:" if aime else ":material/favorite_border:",
                     help="Retirer de mes coups de cœur" if aime else "Ajouter à mes coups de cœur",
                     type="primary" if aime else "secondary", use_container_width=True,
                     on_click=changer_liste, args=(COEUR, work_id, titre))
    col_lire.button("" if compact else "À lire", key=f"lire_{contexte}_{work_id}",
                    icon=":material/bookmark_added:" if a_lire else ":material/bookmark_add:",
                    help="Retirer de ma liste à lire" if a_lire else "Ajouter à ma liste à lire",
                    type="primary" if a_lire else "secondary", use_container_width=True,
                    on_click=changer_liste, args=(A_LIRE, work_id, titre))


# ------------------------------------------------------------------
# Les blocs de la page
# ------------------------------------------------------------------
def style_page():
    """Habille le conteneur « hero » en bandeau dégradé, avec la recherche et les thèmes dedans."""
    html("""
    <style>
    .st-key-hero {
        background: linear-gradient(135deg, #1F8A80 0%, #344F8C 50%, #6E4CD3 100%);
        border-radius: 28px; padding: clamp(24px, 4vw, 44px); gap: 14px; margin-bottom: 20px;
    }
    .st-key-hero p { color: #FFFFFF; }
    .consigne-recherche { color: #FFFFFF; font-size: 1rem; }

    /* ---- Bandeau « vitrine de librairie » : texte à gauche, pile de livres à droite ---- */
    .badge-bandeau {
        display: inline-block; padding: 6px 12px; border-radius: 999px; background: rgba(255,255,255,0.16);
        color: #FFFFFF; font-size: 0.8rem; font-weight: 800; letter-spacing: 0.05em;
    }
    .pile-livres { position: relative; height: 280px; max-width: 340px; margin: 0 auto; }
    .livre-deco {
        position: absolute; border-radius: 6px 12px 12px 6px; box-shadow: 0 18px 30px rgba(10,20,50,0.35);
        display: flex; flex-direction: column; justify-content: flex-end; padding: 14px; box-sizing: border-box;
        color: #FFFFFF; font-weight: 700; font-size: 0.85rem;
    }
    .livre-deco::before {
        content: ""; position: absolute; left: 8px; top: 0; bottom: 0; width: 3px; background: rgba(255,255,255,0.35);
    }
    .livre-deco::after { content: ""; display: block; height: 3px; width: 40px; background: rgba(255,255,255,0.6); margin-top: 6px; }

    /* la barre de recherche : un seul bloc blanc avec Titre/Auteur, le champ et le bouton */
    .st-key-barre {
        background: #FFFFFF; border-radius: 20px; padding: 8px 8px 8px 10px;
        box-shadow: 0 14px 30px rgba(10,20,60,0.25);
    }
    .st-key-mode_recherche button { border: none; background: #EEF1F8; min-height: 44px; padding: 0 12px; }
    .st-key-mode_recherche p { white-space: nowrap; overflow: visible; }
    .st-key-mode_recherche button p { color: #6B7A9C; font-weight: 800; }
    .st-key-mode_recherche button[data-testid="stBaseButton-segmented_controlActive"] {
        background: #344F8C;
    }
    .st-key-mode_recherche button[data-testid="stBaseButton-segmented_controlActive"] p { color: #FFFFFF; }

    /* ---- 4e de couverture : la couverture se retourne (clic sur « Retourner le livre ») ---- */
    .livre-flip { perspective: 1400px; }
    .flip-inner { position: relative; aspect-ratio: 2 / 3; transition: transform 0.8s ease; transform-style: preserve-3d; }
    .livre-flip:has(details[open]) .flip-inner { transform: rotateY(180deg); }
    .flip-recto, .flip-verso {
        position: absolute; inset: 0; backface-visibility: hidden; -webkit-backface-visibility: hidden;
        border-radius: 12px; overflow: hidden;
    }
    .flip-recto img { height: 100%; }
    .flip-verso {
        transform: rotateY(180deg); box-sizing: border-box; padding: 18px 16px 12px;
        background: #FBF6EC; color: #2E2A24; font-family: Georgia, "Times New Roman", serif;
        display: flex; flex-direction: column; gap: 6px;
        box-shadow: inset -8px 0 14px rgba(0,0,0,0.08), 0 10px 24px rgba(36,54,95,0.18);
    }
    .verso-auteur { font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase; color: #8A7A5C; }
    .verso-titre { font-size: 1.15rem; font-weight: 700; line-height: 1.2; }
    .verso-trait { width: 36px; height: 2px; background: #C9A85C; margin: 2px 0; }
    .verso-resume { flex: 1; overflow-y: auto; font-size: 0.85rem; line-height: 1.5; font-style: italic; padding-right: 4px; }
    .verso-infos { font-family: inherit; font-size: 0.75rem; color: #5E5440; line-height: 1.5; }
    .verso-bas { display: flex; align-items: flex-end; gap: 8px; font-size: 0.65rem; color: #5E5440; flex-wrap: wrap; }
    .verso-codebarre { width: 70px; height: 24px;
        background: repeating-linear-gradient(90deg, #2E2A24 0 2px, transparent 2px 4px, #2E2A24 4px 5px, transparent 5px 7px); }
    .verso-reseau { margin-left: auto; font-weight: 700; color: #3E5A94; }
    .flip-bouton { margin-top: 10px; text-align: center; }
    .flip-bouton summary {
        list-style: none; cursor: pointer; display: inline-block; padding: 8px 16px; border-radius: 12px;
        background: #3E5A94; color: #FFFFFF; font-weight: 700; font-size: 0.95rem;
    }
    .flip-bouton summary::-webkit-details-marker { display: none; }
    .flip-bouton[open] summary { background: #FFFFFF; color: #3E5A94; border: 2px solid #3E5A94; }
    .flip-bouton .t2, .flip-bouton[open] .t1 { display: none; }
    .flip-bouton[open] .t2 { display: inline; }

    /* champ de recherche blanc et bouton « Rechercher » corail */
    .st-key-saisie div[data-baseweb="select"] > div {
        min-height: 56px; font-size: 1.05rem; border-radius: 16px; border: none; background: #FFFFFF;
    }
    .st-key-saisie div[data-baseweb="select"] input, .st-key-saisie div[data-baseweb="select"] span { color: #24365F; }
    .st-key-hero [data-testid="stTextInput"] input {
        min-height: 56px; font-size: 1.1rem; border-radius: 16px; background: #FFFFFF; color: #24365F;
    }
    .st-key-hero [data-testid="stTextInput"] div[data-baseweb="input"] { border-radius: 16px; border: none; }
    .st-key-bouton_rechercher button {
        min-height: 56px; border-radius: 16px; border: none; background: #FF7A5C;
        box-shadow: 0 6px 18px rgba(255, 122, 92, 0.45);
    }
    .st-key-bouton_rechercher button:hover { background: #F2603F; }
    .st-key-bouton_rechercher button p { color: #FFFFFF; font-weight: 800; font-size: 1.05rem; }

    /* « Pas d'idée ? Laissez-vous surprendre » : un simple lien */
    .st-key-surprise button p { color: #FFFFFF; text-decoration: underline; font-weight: 700; }

    /* « Vouliez-vous dire » : propositions en étiquettes blanches */
    .st-key-suggestions { flex-direction: row; flex-wrap: wrap; gap: 8px; }
    .st-key-suggestions button { border-radius: 999px; border: none; background: #FFFFFF; }
    .st-key-suggestions button p { color: #5B3FC0; font-weight: 700; }

    /* thèmes : étiquettes blanches, chaque thème a sa couleur ; le thème choisi est plein */
    .st-key-themes button {
        min-height: 44px; border-radius: 999px; border: none; background: #FFFFFF;
    }
    .st-key-bouton_roman button p { color: #5B3FC0; font-weight: 800; }
    .st-key-bouton_roman button[data-testid="stBaseButton-primary"] { background: #5B3FC0; }
    .st-key-bouton_roman button[data-testid="stBaseButton-primary"] p { color: #FFFFFF; }
    .st-key-bouton_policier button p { color: #2D447A; font-weight: 800; }
    .st-key-bouton_policier button[data-testid="stBaseButton-primary"] { background: #2D447A; }
    .st-key-bouton_policier button[data-testid="stBaseButton-primary"] p { color: #FFFFFF; }
    .st-key-bouton_histoire button p { color: #1F6F69; font-weight: 800; }
    .st-key-bouton_histoire button[data-testid="stBaseButton-primary"] { background: #1F6F69; }
    .st-key-bouton_histoire button[data-testid="stBaseButton-primary"] p { color: #FFFFFF; }
    .st-key-bouton_biographie button p { color: #C84A30; font-weight: 800; }
    .st-key-bouton_biographie button[data-testid="stBaseButton-primary"] { background: #C84A30; }
    .st-key-bouton_biographie button[data-testid="stBaseButton-primary"] p { color: #FFFFFF; }
    .st-key-bouton_pratique button p { color: #9A6A00; font-weight: 800; }
    .st-key-bouton_pratique button[data-testid="stBaseButton-primary"] { background: #9A6A00; }
    .st-key-bouton_pratique button[data-testid="stBaseButton-primary"] p { color: #FFFFFF; }

    /* ---- Téléphone (écran étroit) : bandeau plus compact, thèmes en petites étiquettes côte à côte ---- */
    @media (max-width: 640px) {
        .st-key-hero { padding: 20px 16px; gap: 10px; border-radius: 20px; }
        .st-key-hero .sous-titre-bandeau { font-size: 1rem !important; margin-top: 6px !important; }
        .st-key-saisie div[data-baseweb="select"] > div { min-height: 48px; font-size: 1rem; }
        .st-key-bouton_rechercher button { min-height: 48px; }
        .st-key-themes [data-testid="stHorizontalBlock"] {
            flex-direction: row !important; flex-wrap: wrap !important; gap: 8px !important;
        }
        .st-key-themes [data-testid="stColumn"] {
            flex: 0 0 auto !important; width: auto !important; min-width: 0 !important;
        }
        .st-key-themes [data-testid="stColumn"]:first-child { flex: 1 1 100% !important; }
        .st-key-themes button { min-height: 38px; padding: 0 14px; }
        .pile-livres { display: none; }
        .st-key-hero [data-testid="stColumn"]:has(.pile-livres) { display: none; }
        .titre-bandeau { font-size: 1.9rem !important; }
        /* grande fiche et livre du jour : couverture centrée, pas en pleine largeur */
        .cadre-fiche { max-width: 280px; margin: 0 auto; }
    }
    </style>
    """)


def titre_bandeau(nb_livres):
    nb = f"{nb_livres:,}".replace(",", "\u00a0")
    html(f"""
    <span class="badge-bandeau">✨ {nb} LIVRES DANS LE RÉSEAU</span>
    <div class="titre-bandeau" style="color:#FFFFFF; font-size: clamp(2rem, 3.6vw, 2.9rem); font-weight:700;
         line-height:1.1; margin-top:14px;">
        Votre prochaine lecture<br><span style="color:#FFD08A;">vous attend.</span>
    </div>
    <div class="sous-titre-bandeau" style="color:rgba(255,255,255,0.92); font-size:1.15rem; margin-top:10px;">
        Un livre aimé = cinq autres à découvrir.
    </div>
    """)


def pile_de_livres():
    """Décor du bandeau : trois livres dessinés (pas de vraies couvertures)."""
    html("""
    <div class="pile-livres">
      <div class="livre-deco" style="left:0; top:70px; width:120px; height:180px; transform:rotate(-14deg);
           background:linear-gradient(160deg,#FF9A7A,#FF6F61);">Roman</div>
      <div class="livre-deco" style="left:190px; top:50px; width:120px; height:180px; transform:rotate(8deg);
           background:linear-gradient(160deg,#F5C55B,#D69A1F);">Policier</div>
      <div class="livre-deco" style="left:90px; top:20px; width:140px; height:210px; transform:rotate(-3deg); z-index:2;
           background:linear-gradient(160deg,#8FE0D3,#2A8F87);">Coup de cœur</div>
    </div>
    """)


def fiche_livre(livre):
    """Le livre choisi : couverture, pastilles, résumé."""
    i = infos(livre)
    resume, traduit = resume_affiche(livre)
    resume = escape(accroche(resume))
    pastilles = "".join(
        f'<span style="padding:6px 14px; border-radius:999px; background:#F2F6FB; font-size:0.95rem;">{p}</span>'
        for p in [i["theme"], i["annee"], f'<span style="color:{OR}">★</span> {i["note"]} / 5' if i["note"] else ""] if p)
    with st.container(border=True):
        col_image, col_texte = st.columns([1.5, 3], gap="large")
        with col_image:
            html(f'<div class="cadre-fiche">{couverture_retournable(livre)}</div>')
        with col_texte:
            html(f"""
            <div style="font-size:0.85rem; font-weight:700; letter-spacing:0.08em; color:#4A5F8C;">VOUS AVEZ AIMÉ</div>
            <div style="font-size:1.9rem; font-weight:700; color:#2B3F6B; margin-top:6px;">{i["titre"]}</div>
            {ligne_original(i)}
            <div style="font-size:1.1rem; font-weight:600; margin-top:4px;">{i["auteur"]}</div>
            <div style="display:flex; flex-wrap:wrap; gap:8px; margin:12px 0;">{pastilles}</div>
            <div style="font-size:1.05rem; line-height:1.6;">{resume}</div>
            <div style="font-size:0.9rem; color:#4A5F8C; margin-top:8px;">📖 Retournez le livre pour lire le résumé complet.</div>
            """)
            _, col_boutons = st.columns([1, 1.6])
            with col_boutons:
                boutons_listes(livre, "fiche", compact=False)


def carte_suggestion(livre, match=None, contexte="suggestion", bouton_proches=False):
    """Carte d'un livre : couverture (+ % de ressemblance), titre, auteur, note, résumé en popover."""
    i = infos(livre)
    couleur = COULEURS_THEMES.get(livre["Thème"], "#5B7DBA")
    with st.container(border=True):
        html(f'<div style="height:6px; border-radius:6px; background:{couleur}; margin-bottom:4px;"></div>')
        html(image_couverture(livre, badge=f"{match:.0f} % proche" if match is not None else None))
        html(f"""
        <div style="height:2.8em; overflow:hidden; font-weight:700; font-size:1.02rem; line-height:1.4em; margin-top:10px;
                    display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical;">{i["titre"]}</div>
        <div style="font-size:0.92rem; color:#4A5F8C; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{i["auteur"]}</div>
        <div style="font-size:0.95rem; font-weight:700; margin-top:4px;">{f'<span style="color:{OR}">★</span> {i["note"]} / 5' if i["note"] else '&nbsp;'}</div>
        """)
        with st.popover("Voir le résumé", use_container_width=True):
            st.markdown(f"**{titre_affiche(livre)}**")
            if i["titre_original"]:
                st.caption(f"Titre original : {titre_original(livre)}")
            st.caption(" · ".join(p for p in [i["auteur"], i["annee"], i["theme"]] if p))
            resume, traduit = resume_affiche(livre)
            st.write(resume)
            if traduit:
                st.caption("🌐 Résumé traduit automatiquement")
        if bouton_proches:
            st.button("Livres proches", key=f"proches_{contexte}_{livre['work_id']}", icon=":material/auto_awesome:",
                      on_click=voir_livres_proches, args=(livre["titre"],), use_container_width=True)
        boutons_listes(livre, contexte)


def carte_rayon(livre):
    """Carte compacte (version B) : petite couverture, titre, auteur · année, note ; résumé en popover."""
    i = infos(livre)
    details = " · ".join(p for p in [i["auteur"], i["annee"]] if p)
    with st.container(border=True):
        html(f"""
        <div class="carte-rayon" style="display:flex; gap:14px; align-items:center;">
            <img class="couverture livre" loading="lazy" onload="this.classList.remove(this.classList[0])" src="{url_couverture(livre["cover_id"], "S")}" alt=""
                 onerror="this.src='{COUVERTURE_PAR_DEFAUT}'"
                 style="width:64px; aspect-ratio:2/3; object-fit:cover; border-radius:8px; flex:0 0 auto;">
            <div style="min-width:0;">
                <div style="font-weight:700; font-size:1rem; line-height:1.3; height:2.6em; overflow:hidden;
                            display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical;">{i["titre"]}</div>
                <div style="font-size:0.9rem; color:#4A5F8C; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{details}</div>
                <div style="font-size:0.9rem; font-weight:700; margin-top:2px;">{f'<span style="color:{OR}">★</span> {i["note"]} / 5' if i["note"] else ''}</div>
            </div>
        </div>
        """)
        with st.popover("Voir le résumé", use_container_width=True):
            st.markdown(f"**{titre_affiche(livre)}**")
            if i["titre_original"]:
                st.caption(f"Titre original : {titre_original(livre)}")
            st.caption(" · ".join(p for p in [i["auteur"], i["annee"], i["theme"]] if p))
            resume, traduit = resume_affiche(livre)
            st.write(resume)
            if traduit:
                st.caption("🌐 Résumé traduit automatiquement")
        boutons_listes(livre, "rayon")


# ------------------------------------------------------------------
# Page d'ouverture (avant toute recherche) : « Comment ça marche ? » et « Le livre du jour »
# ------------------------------------------------------------------
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]


def comment_ca_marche(nb_livres):
    etapes = [
        ("1", "Choisissez un livre", "Un livre que vous avez aimé, ou laissez-vous surprendre.", "#E4ECFA", "#3E5A94"),
        ("2", "Nous le comparons", f"Aux {nb_livres:,} livres du réseau : sujets, genre, époque.".replace(",", " "),
         "#DDF4F1", "#1F6F69"),
        ("3", "Découvrez 5 lectures", "Des livres proches, disponibles en français dans le réseau.",
         "#EEE8FD", "#6A4BC4"),
    ]
    cartes = "".join(f"""
    <div style="background:#FFFFFF; border:1px solid #DCE4F2; border-radius:20px; padding:20px;
                display:flex; gap:16px; align-items:flex-start;">
        <span style="flex:0 0 48px; height:48px; border-radius:999px; background:{fond}; color:{encre};
                     display:flex; align-items:center; justify-content:center; font-weight:700; font-size:1.25rem;">{num}</span>
        <div><div style="font-weight:700; font-size:1.1rem;">{titre}</div>
             <div style="color:#4A5F8C; line-height:1.5; margin-top:4px;">{texte}</div></div>
    </div>""" for num, titre, texte, fond, encre in etapes)
    titre_section("Comment ça marche ?", "Trois étapes, pas besoin de compte.")
    html(f'<div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:16px;">{cartes}</div>')


def choisir_livre_du_jour(livres):
    """Un livre bien noté, en français, avec couverture et résumé ; le même toute la journée pour tous."""
    candidats = livres[livres["disponible_fr"].astype(bool) & livres["cover_id"].notna()
                       & livres["resume"].notna() & (livres["nb_notes"] >= 20)]
    candidats = candidats.nlargest(300, "moy_pondere").sort_values("work_id")
    return candidats.iloc[date.today().toordinal() % len(candidats)]


def voir_livres_proches(titre):
    st.session_state["mode_recherche"] = "Titre"
    st.session_state["recherche"] = titre
    st.session_state["theme"] = None


def livre_du_jour(livres):
    livre = choisir_livre_du_jour(livres)
    i = infos(livre)
    aujourdhui = date.today()
    etiquette = f"Le livre du jour · {JOURS[aujourdhui.weekday()]} {aujourdhui.day} {MOIS[aujourdhui.month - 1]}"
    resume, traduit = resume_affiche(livre)
    resume = escape(resume[:320].rsplit(" ", 1)[0] + "…" if len(resume) > 320 else resume)
    pastilles = "".join(
        f'<span style="padding:6px 14px; border-radius:999px; background:#F2F6FB; font-size:0.95rem;">{p}</span>'
        for p in [i["theme"], i["annee"], f'<span style="color:{OR}">★</span> {i["note"]} / 5' if i["note"] else ""] if p)

    st.write("")
    with st.container(border=True):
        col_image, col_texte = st.columns([1.5, 3], gap="large")
        with col_image:
            html(f'<div class="cadre-fiche">{couverture_retournable(livre)}</div>')
        with col_texte:
            html(f"""
            <span style="display:inline-block; padding:5px 12px; border-radius:999px; background:#EEE8FD; color:#6A4BC4;
                         font-size:0.8rem; font-weight:700; letter-spacing:0.06em; text-transform:uppercase;">{etiquette}</span>
            <div style="font-size:1.9rem; font-weight:700; color:#2B3F6B; margin-top:10px;">{i["titre"]}</div>
            {ligne_original(i)}
            <div style="font-size:1.1rem; font-weight:600; margin-top:4px;">{i["auteur"]}</div>
            <div style="display:flex; flex-wrap:wrap; gap:8px; margin:12px 0;">{pastilles}</div>
            <div style="font-size:1.05rem; line-height:1.6;">{resume}</div>
            {mention_traduction(traduit)}
            <div style="font-size:0.9rem; color:#4A5F8C; margin-top:8px;">📖 Retournez le livre pour lire le résumé complet.</div>
            """)
            col_bouton, col_listes, _ = st.columns([1.4, 1.6, 1], vertical_alignment="center")
            with col_bouton:
                st.button("Voir les livres proches", key="jour_proches", type="primary", icon=":material/auto_awesome:",
                          on_click=voir_livres_proches, args=(livre["titre"],), use_container_width=True)
            with col_listes:
                boutons_listes(livre, "jour", compact=False)
            st.caption("Un nouveau livre chaque jour, choisi parmi les mieux notés et disponibles en français.")


def livres_de_l_auteur(livres, auteur):
    """Tous les livres d'un auteur (en 1er, 2e ou 3e auteur), du mieux noté au moins bien noté."""
    du_auteur = livres[(livres[["auteur_1", "auteur_2", "auteur_3"]] == auteur).any(axis=1)]
    du_auteur = du_auteur.sort_values("moy_pondere", ascending=False)
    nb = len(du_auteur)
    titre_section(f"Les livres de {escape(auteur)}",
                  f"{nb} livre{'s' if nb > 1 else ''} dans le réseau, du mieux noté au moins bien noté. "
                  "Cliquez sur « Livres proches » pour des idées de lecture.")
    for debut in range(0, min(nb, 10), 5):
        for col, (_, livre) in zip(st.columns(5), du_auteur.iloc[debut:debut + 5].iterrows()):
            with col:
                carte_suggestion(livre, contexte="auteur", bouton_proches=True)
    if nb > 10:
        st.caption(f"Les 10 mieux notés sur {nb}.")


# ------------------------------------------------------------------
# Les actions des boutons
# ------------------------------------------------------------------
def normaliser(texte):
    return " ".join(str(texte).lower().split())


def lancer_recherche(livres):
    """Bouton « Rechercher » (ou Entrée) : trouve le livre ou l'auteur tapé, même mal écrit."""
    saisie = normaliser(st.session_state.get("saisie", ""))
    st.session_state["suggestions"] = []
    st.session_state["aucun_resultat"] = False
    st.session_state["theme"] = None
    if not saisie:
        return
    if st.session_state.get("mode_recherche", "Titre") == "Titre":
        libelles = libelles_recherche()                     # {titre original: libellé affiché}
        choix = {normaliser(l): t for t, l in libelles.items()}
        choix.update({normaliser(t): t for t in libelles})
        cle_session = "recherche"
    else:
        auteurs = pd.unique(livres[["auteur_1", "auteur_2", "auteur_3"]].stack().dropna())
        choix = {normaliser(a): a for a in auteurs}
        cle_session = "recherche_auteur"
    st.session_state["recherche"] = None
    st.session_state["recherche_auteur"] = None

    # 1) correspondance exacte  2) titres qui contiennent la saisie  3) titres proches (fautes de frappe)
    if saisie in choix:
        st.session_state[cle_session] = choix[saisie]
        return
    trouves = list(dict.fromkeys(v for k, v in choix.items() if saisie in k))
    if not trouves:
        proches = difflib.get_close_matches(saisie, list(choix), n=6, cutoff=0.6)
        trouves = list(dict.fromkeys(choix[k] for k in proches))
    if len(trouves) == 1:
        st.session_state[cle_session] = trouves[0]
    elif trouves:
        st.session_state["suggestions"] = trouves[:8]
    else:
        st.session_state["aucun_resultat"] = True


def choisir_suggestion(valeur):
    cle_session = "recherche" if st.session_state.get("mode_recherche", "Titre") == "Titre" else "recherche_auteur"
    st.session_state[cle_session] = valeur
    st.session_state["suggestions"] = []


def changer_mode():
    if not st.session_state.get("mode_recherche"):
        st.session_state["mode_recherche"] = "Titre"
    st.session_state["saisie"] = None
    for cle in ["recherche", "recherche_auteur"]:
        st.session_state[cle] = None
    st.session_state["suggestions"] = []
    st.session_state["aucun_resultat"] = False


def livre_au_hasard(titres):
    """« Surprenez-moi » : choisit un livre au hasard dans la recherche."""
    st.session_state["mode_recherche"] = "Titre"
    st.session_state["recherche"] = titres.sample(1).iloc[0]
    st.session_state["theme"] = None
    st.session_state["suggestions"] = []


def choisir_theme(theme):
    """Clic sur un thème : on l'affiche (ou on le désélectionne s'il l'était déjà)."""
    if st.session_state.get("theme") == theme:
        st.session_state["theme"] = None
    else:
        st.session_state["theme"] = theme
        st.session_state["recherche"] = None
        st.session_state["recherche_auteur"] = None
        st.session_state["suggestions"] = []


# ------------------------------------------------------------------
# La page
# ------------------------------------------------------------------
def afficher():
    livres = charger_livres()
    # la recherche garde le titre original comme valeur (c'est lui que le moteur utilise),
    # mais affiche « Titre français (titre original) » : on peut taper l'un ou l'autre
    libelles = libelles_recherche()
    titres = pd.Series(sorted(libelles, key=lambda t: libelles[t].lower()))

    style_page()

    st.session_state.setdefault("mode_recherche", "Titre")

    with st.container(key="hero"):
        col_texte, col_pile = st.columns([1.9, 1], vertical_alignment="center", gap="large")
        with col_pile:
            pile_de_livres()
        with col_texte:
            titre_bandeau(len(livres))

            # 1. Recherche par titre ou par auteur : on tape, puis « Rechercher » (ou Entrée)
            with st.container(key="barre"):
                col_mode, col_form = st.columns([1.8, 5], vertical_alignment="center", gap="small")
                mode = col_mode.segmented_control("Chercher par", ["Titre", "Auteur"], key="mode_recherche",
                                                  label_visibility="collapsed", on_change=changer_mode) or "Titre"
                with col_form:
                    # liste qui se complète pendant qu'on tape (« harry » → Harry Potter…) ;
                    # un texte hors liste est accepté aussi : la recherche tolérante prend le relais
                    if mode == "Titre":
                        options = sorted(libelles.values(), key=str.lower)
                    else:
                        options = sorted(pd.unique(livres[["auteur_1", "auteur_2", "auteur_3"]].stack().dropna()),
                                         key=str.lower)
                    col_saisie, col_bouton = st.columns([2.4, 1.4], vertical_alignment="center", gap="small")
                    col_saisie.selectbox("Recherche", options, index=None, key="saisie",
                                         accept_new_options=True, label_visibility="collapsed",
                                         placeholder=("Tapez : harry, misery, petit prince…" if mode == "Titre"
                                                      else "Tapez : agatha, stephen king…"),
                                         on_change=lancer_recherche, args=(livres,))
                    col_bouton.button("Rechercher", icon=":material/search:", type="primary", key="bouton_rechercher",
                                      use_container_width=True, on_click=lancer_recherche, args=(livres,))

            # plusieurs résultats possibles : « Vouliez-vous dire… »
            suggestions = st.session_state.get("suggestions", [])
            if suggestions:
                html('<div class="consigne-recherche"><b>Vouliez-vous dire :</b></div>')
                with st.container(key="suggestions"):
                    for n, valeur in enumerate(suggestions):
                        texte = libelles.get(valeur, valeur) if mode == "Titre" else valeur
                        st.button(texte, key=f"suggestion_{n}", on_click=choisir_suggestion, args=(valeur,))
            elif st.session_state.get("aucun_resultat"):
                html('<div class="consigne-recherche">😕 Aucun résultat. Vérifiez l’orthographe, '
                     'ou essayez quelques mots du titre.</div>')

            st.button("✨ Pas d'idée ? Laissez-vous surprendre", key="surprise", type="tertiary",
                      on_click=livre_au_hasard, args=(titres,))

            titre = st.session_state.get("recherche") if mode == "Titre" else None
            auteur = st.session_state.get("recherche_auteur") if mode == "Auteur" else None

        # 2. Les thèmes en étiquettes
        theme = st.session_state.get("theme")
        themes = [t for t in NOMS_THEMES if t in set(livres["Thème"].dropna())]
        with st.container(key="themes"):
            cols = st.columns([1.3] + [1] * len(themes), vertical_alignment="center")
            cols[0].markdown("**Ou parcourez :**")
            for col, t in zip(cols[1:], themes):
                col.button(f"{ICONES_THEMES[t]} {NOMS_THEMES[t]}", key=f"bouton_{t}", on_click=choisir_theme, args=(t,),
                           type="primary" if t == theme else "secondary", use_container_width=True)

    # 3. Un livre choisi : sa fiche, 5 suggestions, le même rayon
    if titre:
        livre = livres[livres["titre"] == titre].iloc[0]
        fiche_livre(livre)

        base, knn, X = charger_moteur()
        recos, idx = fiveneighbors(titre, base, knn, X)

        titre_section(f"Parce que vous avez aimé {escape(titre_affiche(livre))}",
                      "Cinq livres proches par leurs sujets, leur genre et leur époque.")
        for col, (_, reco) in zip(st.columns(5), recos.iterrows()):
            with col:
                carte_suggestion(base.loc[reco["indices"]], match=reco["match%"])

        rayon = base.loc[idx, "cluster"]
        deja_vus = [idx] + recos["indices"].tolist()
        meme_rayon = (base[(base["cluster"] == rayon) & (~base.index.isin(deja_vus))]
                      .sort_values("moy_pondere", ascending=False).head(4))
        if not meme_rayon.empty:
            titre_section("Dans le même rayon",
                          f"Les mieux notés parmi {(base['cluster'] == rayon).sum()} livres de ce rayon.")
            for col, (_, livre_rayon) in zip(st.columns(4), meme_rayon.iterrows()):
                with col:
                    carte_rayon(livre_rayon)

    # 4. Un auteur choisi : ses livres
    elif auteur:
        livres_de_l_auteur(livres, auteur)

    # 5. Un thème choisi : ses coups de cœur
    elif theme:
        titre_section(f"Les coups de cœur des lecteurs · {NOMS_THEMES[theme]}",
                      "Les livres les mieux notés de ce rayon.")
        meilleurs = (livres[livres["Thème"] == theme]
                     .sort_values("moy_pondere", ascending=False).head(5))
        for col, (_, livre) in zip(st.columns(5), meilleurs.iterrows()):
            with col:
                carte_suggestion(livre)

    # 6. Rien de choisi : page d'ouverture
    else:
        comment_ca_marche(len(livres))
        livre_du_jour(livres)
