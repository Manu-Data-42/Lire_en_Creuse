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
    livres = pd.read_csv(DOSSIER / "data" / "livres_app.csv",
                         dtype={"isbn13": "string", "isbn13_fr": "string"})
    # Titres et résumés en français (colonnes ajoutées par Manuel dans NB_reco).
    # Tant qu'elles n'existent pas, on les crée vides : le site affiche alors les originaux.
    for colonne in ["titre_fr", "resume_fr"]:
        if colonne not in livres.columns:
            livres[colonne] = pd.NA
        livres[colonne] = livres[colonne].replace(r"^\s*$", pd.NA, regex=True)
    return livres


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


# ------------------------------------------------------------------
# Français d'abord : titre et résumé en français s'ils existent, sinon l'original
# ------------------------------------------------------------------
def titre_affiche(livre):
    """Le titre français s'il existe, sinon le titre original."""
    return str(livre["titre_fr"]) if pd.notna(livre.get("titre_fr")) else str(livre["titre"])


def titre_original(livre):
    """Le titre original, seulement s'il est différent du titre français affiché (sinon "")."""
    if pd.notna(livre.get("titre_fr")) and str(livre["titre_fr"]).strip().lower() != str(livre["titre"]).strip().lower():
        return str(livre["titre"])
    return ""


def resume_affiche(livre):
    """(résumé nettoyé, traduit ?) : le résumé français s'il existe, sinon l'original."""
    if pd.notna(livre.get("resume_fr")):
        # « traduit » seulement si le texte a vraiment changé (un résumé déjà en français reste tel quel)
        traduit = str(livre["resume_fr"]).strip() != str(livre.get("resume", "")).strip()
        return nettoyer_resume(livre["resume_fr"]), traduit
    return nettoyer_resume(livre["resume"]), False


def libelle_recherche(livre):
    """Texte proposé dans la barre de recherche : « Titre français (titre original) »."""
    original = titre_original(livre)
    return f"{titre_affiche(livre)} ({original})" if original else titre_affiche(livre)


@st.cache_data
def libelles_recherche():
    """{titre original: libellé affiché dans la recherche}, calculé une seule fois."""
    livres = charger_livres().drop_duplicates("titre")
    return {livre["titre"]: libelle_recherche(livre) for _, livre in livres.iterrows()}
