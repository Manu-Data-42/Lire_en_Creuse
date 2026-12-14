# Application « Que lire ensuite ? » · Réseau Lire en Creuse Bruyere · Data Pulse
# Lancement : streamlit run app/app.py (depuis la racine du dépôt)
from pathlib import Path

import streamlit as st
from streamlit_option_menu import option_menu

from vues import accueil, reseau, lecteur, admin, confidentialite

ASSETS = Path(__file__).parent / "assets"

# Titre et icône de l'onglet du navigateur
st.set_page_config(page_title="Que lire ensuite ? · Lire en Creuse",
                   page_icon=str(ASSETS / "icone_lire_en_creuse_datapulse.png"),
                   layout="wide")

# Les pages du site : nom dans le menu → fichier dans vues/
PAGES = {
    "Accueil": accueil,
    "Le réseau": reseau,
    "Espace lecteur": lecteur,
    "Admin": admin,
    "Confidentialité": confidentialite,
}

# Barre latérale : logo puis menu
with st.sidebar:
    st.image(str(ASSETS / "logo_lire_en_creuse_datapulse.png"), use_container_width=True)
    choix = option_menu(None, list(PAGES),
                        icons=["house", "geo-alt", "heart", "bar-chart", "shield-lock"],
                        default_index=0)

# Affiche la page choisie
PAGES[choix].afficher()