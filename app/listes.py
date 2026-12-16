# Les listes de chaque lecteur : « coups de cœur » et « à lire » · responsable : Fatiha
# Enregistrées dans data/listes_lecteurs.csv (une ligne = un lecteur, un livre, une liste).
# Le dossier data/ n'est pas envoyé sur GitHub : chaque ordinateur garde ses propres listes.
from pathlib import Path

import pandas as pd

FICHIER = Path(__file__).parent / "data" / "listes_lecteurs.csv"
COLONNES = ["identifiant", "work_id", "liste"]

COEUR, A_LIRE = "coeur", "a_lire"

# Listes de démonstration de Marguerite, créées si le fichier n'existe pas encore
DEMO = [
    ("marguerite", "OL81634W", COEUR),      # Misery
    ("marguerite", "OL3332541W", COEUR),    # The Female Man
    ("marguerite", "OL46309W", COEUR),      # Second Foundation
    ("marguerite", "OL10267W", COEUR),      # Vol de nuit
    ("marguerite", "OL471565W", A_LIRE),    # And Then There Were None
    ("marguerite", "OL36633W", A_LIRE),     # Rebecca
    ("marguerite", "OL8996439W", A_LIRE),   # Il nome della rosa
]


def _lire():
    if not FICHIER.exists():
        pd.DataFrame(DEMO, columns=COLONNES).to_csv(FICHIER, index=False)
    return pd.read_csv(FICHIER, dtype=str)


def livres_de(identifiant, liste):
    """Les work_id d'une liste d'un lecteur, du plus récent au plus ancien."""
    tout = _lire()
    choix = tout[(tout["identifiant"] == identifiant) & (tout["liste"] == liste)]
    return choix["work_id"].tolist()[::-1]


def contient(identifiant, liste, work_id):
    return work_id in livres_de(identifiant, liste)


def basculer(identifiant, liste, work_id):
    """Ajoute le livre à la liste, ou le retire s'il y est déjà."""
    tout = _lire()
    deja = ((tout["identifiant"] == identifiant) & (tout["liste"] == liste)
            & (tout["work_id"] == work_id))
    if deja.any():
        tout = tout[~deja]
    else:
        tout = pd.concat([tout, pd.DataFrame([[identifiant, work_id, liste]], columns=COLONNES)])
    tout.to_csv(FICHIER, index=False)


def toutes_les_listes():
    """Toutes les lignes de toutes les listes (pour les statistiques de l'espace pro)."""
    return _lire()
