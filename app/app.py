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

# Largeur maximale du contenu : le site reste lisible sur les grands écrans
st.markdown("""
<style>
.block-container { max-width: 1250px; margin: auto; }
section[data-testid="stSidebar"] .stButton button { justify-content: flex-start; color: #4A5F8C; }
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
    "Espace professionnel": admin,
    "Confidentialité": confidentialite,
}

with st.sidebar:
    st.image(str(ASSETS / "logo_lire_en_creuse_datapulse.png"), use_container_width=True)
    choix = option_menu(None, list(PAGES), icons=[icone for icone, _ in PAGES.values()],
                        default_index=0, key="menu")

    # Un nouveau clic dans le menu principal referme une page du bas
    if st.session_state.get("menu_precedent") != choix:
        st.session_state["page_bas"] = None
        st.session_state["menu_precedent"] = choix

    st.divider()
    for nom in PAGES_BAS:
        if st.button(nom, key=f"bas_{nom}", type="tertiary"):
            st.session_state["page_bas"] = nom

# Affiche la page choisie
page_bas = st.session_state.get("page_bas")
if page_bas:
    PAGES_BAS[page_bas].afficher()
else:
    PAGES[choix][1].afficher()
