# Application « Que lire ensuite ? » · Réseau Lire en Creuse Bruyere
# Lancement : streamlit run app/app.py (depuis la racine du dépôt)
from pathlib import Path

import streamlit as st
from streamlit_option_menu import option_menu

from vues import accueil, reseau, lecteur, contact, admin, confidentialite

ASSETS = Path(__file__).parent / "assets"

# Titre et icône de l'onglet du navigateur
st.set_page_config(page_title="Que lire ensuite ? · Lire en Creuse",
                   page_icon=str(ASSETS / "icone_lire_en_creuse_datapulse.png"),
                   layout="wide")

# - largeur maximale du contenu : le site reste lisible sur les grands écrans
# - le bloc « menu_bas » (Espace professionnel, Confidentialité) est poussé en bas du menu :
#   le bloc principal du menu prend toute la hauteur, et ce bloc prend la place libre au-dessus de lui
st.markdown("""
<style>
.block-container { max-width: 1250px; margin: auto; }
section[data-testid="stSidebar"] .stButton button { justify-content: flex-start; color: #4A5F8C; }

section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(.st-key-menu_bas) {
    min-height: calc(100vh - 7rem);
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(.st-key-menu_bas) > :has(.st-key-menu_bas),
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(.st-key-menu_bas) > .st-key-menu_bas {
    margin-top: auto;
}
.st-key-menu_bas { border-top: 1px solid #DCE4F2; padding-top: 0.5rem; gap: 0; }
.st-key-menu_bas .stButton button { font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)

# Menu principal : les pages pour les lecteurs
PAGES = {
    "Accueil": ("house", accueil),
    "Nos médiathèques": ("geo-alt", reseau),
    "Mon espace lecteur": ("heart", lecteur),
    "Nous contacter": ("envelope", contact),
}

# Liens discrets en bas du menu
PAGES_BAS = {
    "Espace professionnel": (":material/work:", admin),
    "Confidentialité": (":material/lock:", confidentialite),
}

# Une page peut demander d'ouvrir une autre page du menu (ex. bouton « Trouver ma prochaine lecture »)
aller_a = st.session_state.pop("aller_a", None)
if aller_a is not None:
    st.session_state["page_bas"] = None

with st.sidebar:
    st.image(str(ASSETS / "logo_lire_en_creuse_datapulse.png"), use_container_width=True)
    choix = option_menu(None, list(PAGES), icons=[icone for icone, _ in PAGES.values()],
                        default_index=0, key="menu",
                        manual_select=list(PAGES).index(aller_a) if aller_a else None)

    # Un nouveau clic dans le menu principal referme une page du bas
    if st.session_state.get("menu_precedent") != choix:
        st.session_state["page_bas"] = None
        st.session_state["menu_precedent"] = choix

    # Les liens du bas, regroupés dans un bloc que le CSS colle en bas du menu
    with st.container(key="menu_bas"):
        for nom, (icone, _) in PAGES_BAS.items():
            if st.button(nom, key=f"bas_{nom}", type="tertiary", icon=icone):
                st.session_state["page_bas"] = nom

# Affiche la page choisie
page_bas = st.session_state.get("page_bas")
if page_bas:
    PAGES_BAS[page_bas][1].afficher()
else:
    PAGES[choix][1].afficher()
