# Fonctions partagées par toutes les pages · responsable : Fatiha
import re
from pathlib import Path

import pandas as pd
import streamlit as st

from recommanded import trainfiveneighbors, cluster

DOSSIER = Path(__file__).parent

# Palette Data Pulse (identique au thème Power BI v3)
PALETTE = ["#5B7DBA", "#4FD1C5", "#A78BFA", "#7EA8F7",
           "#3E5A94", "#8EE3DB", "#C4B2FC", "#A9C6FA"]

# Couverture par défaut : la loutre de la promo (fichier servi par Streamlit depuis app/static/)
COUVERTURE_PAR_DEFAUT = "app/static/couverture_loutre.png"


@st.cache_data
def charger_livres():
    """Charge le catalogue une seule fois (cache, guide 4)."""
    return pd.read_csv(DOSSIER / "data" / "livres_app.csv",
                       dtype={"isbn13": "string", "isbn13_fr": "string"})


@st.cache_resource
def charger_moteur():
    """Entraîne le moteur de Manuel une seule fois au démarrage du site."""
    base = charger_livres().copy()
    knn, X = trainfiveneighbors(base)
    base["cluster"] = cluster(X, 50)["cluster"].values   # le « rayon » de chaque livre
    return base, knn, X


def url_couverture(cover_id, taille="M"):
    """Couverture Open Library, ou la loutre si le livre n'en a pas."""
    if pd.isna(cover_id):
        return COUVERTURE_PAR_DEFAUT
    return f"https://covers.openlibrary.org/b/id/{int(cover_id)}-{taille}.jpg"


def nettoyer_resume(texte):
    """Retire les restes de liens des résumés (« [Source][1] [1]: https://… », URL seules)."""
    if not isinstance(texte, str):
        return "Pas de résumé disponible."
    texte = re.split(r"\(?\[\s*source\s*\]", texte, flags=re.IGNORECASE)[0]
    texte = re.sub(r"https?://\S+", "", texte)
    return texte.strip() or "Pas de résumé disponible."
