import streamlit as st
from streamlit_option_menu import option_menu
from vues import accueil, reseau, lecteur, admin, confidentialite

st.set_page_config(page_title="Que lire ensuite ?", page_icon="📚", layout="wide")

PAGES = {
    "Accueil": accueil,
    "Le réseau": reseau,
    "Espace lecteur": lecteur,
    "Admin · KPI": admin,
    "Confidentialité": confidentialite,
}

with st.sidebar:
    choix = option_menu(None, list(PAGES),
                        icons=["house", "geo-alt", "heart", "bar-chart", "shield-lock"],
                        default_index=0)

PAGES[choix].afficher()