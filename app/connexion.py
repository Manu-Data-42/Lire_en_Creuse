# Connexion des utilisateurs · partagée par l'espace pro et l'espace lecteur
# Les comptes sont dans data/accounts.csv. Les mots de passe n'y sont JAMAIS écrits en clair :
# on garde seulement leur « empreinte » (hachage PBKDF2-SHA256 avec un sel aléatoire, module hashlib).
# Pour vérifier un mot de passe, on recalcule son empreinte et on la compare à celle du fichier.
import hashlib
import secrets
from pathlib import Path

import pandas as pd
import streamlit as st

COMPTES = Path(__file__).parent / "data" / "accounts.csv"
COLONNES = ["identifiant", "empreinte", "role", "prenom"]
ROLES = {"lecteur": "Lecteur", "pro": "Professionnel"}
ITERATIONS = 200_000   # nombre de tours de calcul : rend le « devinage » des mots de passe très lent

CSS_CONNEXION = """
<style>
.st-key-carte_connexion {
    background: #FFFFFF;
    border: 1px solid #DCE4F2;
    border-radius: 24px;
    padding: 1.5rem 1.75rem;
}
.st-key-carte_connexion button[kind="primaryFormSubmit"],
.st-key-carte_connexion button[data-testid="stBaseButton-primaryFormSubmit"] {
    min-height: 52px;
    background: #3E5A94;
    border: none;
    font-weight: 700;
}
</style>
"""


@st.cache_data
def charger_comptes():
    return pd.read_csv(COMPTES, dtype=str)


def enregistrer_comptes(comptes):
    comptes[COLONNES].to_csv(COMPTES, index=False)
    charger_comptes.clear()   # le cache doit relire le fichier modifié


# ------------------------------------------------------------------
# Hachage des mots de passe
# ------------------------------------------------------------------
def hacher(mot_de_passe, sel=None):
    """Renvoie « sel$empreinte ». Le sel (aléatoire) rend deux empreintes différentes
    même si deux personnes ont le même mot de passe."""
    sel = sel or secrets.token_hex(16)
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode("utf-8"),
                                    bytes.fromhex(sel), ITERATIONS).hex()
    return f"{sel}${empreinte}"


def mot_de_passe_correct(mot_de_passe, stocke):
    sel = stocke.split("$")[0]
    return secrets.compare_digest(hacher(mot_de_passe, sel), stocke)


# ------------------------------------------------------------------
# Création et suppression de comptes (utilisées dans l'espace pro)
# ------------------------------------------------------------------
def creer_compte(identifiant, mot_de_passe, role, prenom):
    """Ajoute un compte. Renvoie (True, message) ou (False, raison du refus)."""
    identifiant, prenom = identifiant.strip().lower(), prenom.strip()
    comptes = charger_comptes()
    if not identifiant or not prenom:
        return False, "L'identifiant et le prénom sont obligatoires."
    if not identifiant.replace("_", "").replace("-", "").replace(".", "").isalnum():
        return False, "L'identifiant ne peut contenir que des lettres, des chiffres, et . _ -"
    if identifiant in comptes["identifiant"].values:
        return False, f"L'identifiant « {identifiant} » existe déjà."
    if len(mot_de_passe) < 8:
        return False, "Le mot de passe doit faire au moins 8 caractères."
    if role not in ROLES:
        return False, "Statut inconnu."
    nouveau = pd.DataFrame([[identifiant, hacher(mot_de_passe), role, prenom]], columns=COLONNES)
    enregistrer_comptes(pd.concat([comptes, nouveau], ignore_index=True))
    return True, f"Compte « {identifiant} » créé ({ROLES[role].lower()})."


def supprimer_compte(identifiant):
    comptes = charger_comptes()
    compte = comptes[comptes["identifiant"] == identifiant]
    if compte.empty:
        return False, "Compte introuvable."
    if utilisateur() and utilisateur()["identifiant"] == identifiant:
        return False, "Vous ne pouvez pas supprimer le compte avec lequel vous êtes connecté."
    if compte.iloc[0]["role"] == "pro" and (comptes["role"] == "pro").sum() == 1:
        return False, "Impossible : il doit rester au moins un compte professionnel."
    enregistrer_comptes(comptes[comptes["identifiant"] != identifiant])
    return True, f"Compte « {identifiant} » supprimé."


def utilisateur():
    # renvoie l'utilisateur connecté (un dictionnaire) ou None
    return st.session_state.get("utilisateur")


def est_connecte(role):
    compte = utilisateur()
    return compte is not None and compte["role"] == role


def verifier(identifiant, mot_de_passe, role):
    comptes = charger_comptes()
    ligne = comptes[(comptes["identifiant"] == identifiant.strip().lower()) & (comptes["role"] == role)]
    if ligne.empty or not mot_de_passe_correct(mot_de_passe, ligne.iloc[0]["empreinte"]):
        return None
    compte = ligne.iloc[0].to_dict()
    compte.pop("empreinte")   # l'empreinte ne reste pas en mémoire de session
    return compte


def bloc_connexion(role):
    with st.form(f"connexion_{role}", border=False):
        identifiant = st.text_input("Nom d'utilisateur")
        mot_de_passe = st.text_input("Mot de passe", type="password")
        envoye = st.form_submit_button("Se connecter", type="primary", use_container_width=True)
    if envoye:
        compte = verifier(identifiant, mot_de_passe, role)
        if compte:
            st.session_state["utilisateur"] = compte
            st.rerun()
        else:
            st.error("Nom d'utilisateur ou mot de passe incorrect.")


def bloc_inscription():
    """Un lecteur crée lui-même son compte (statut lecteur uniquement), puis il est connecté."""
    with st.form("inscription", border=False):
        prenom = st.text_input("Votre prénom")
        identifiant = st.text_input("Choisissez un nom d'utilisateur", placeholder="ex. jean.dupont")
        mot_de_passe = st.text_input("Choisissez un mot de passe", type="password",
                                     help="Au moins 8 caractères")
        confirmation = st.text_input("Confirmez le mot de passe", type="password")
        accord = st.checkbox("J'accepte que mon prénom et mes listes de livres soient enregistrés "
                             "pour ce service (voir « Confidentialité »).")
        envoye = st.form_submit_button("Créer mon compte", type="primary", use_container_width=True)
    if envoye:
        if mot_de_passe != confirmation:
            st.error("Les deux mots de passe ne sont pas identiques.")
        elif not accord:
            st.error("Cochez la case d'accord pour créer votre compte.")
        else:
            ok, message = creer_compte(identifiant, mot_de_passe, "lecteur", prenom)
            if ok:
                st.session_state["utilisateur"] = verifier(identifiant, mot_de_passe, "lecteur")
                st.rerun()
            st.error(message)


def formulaire_connexion(role, titre, texte, aide, inscription=False):
    # la carte de connexion, centrée comme sur la maquette ;
    # pour les lecteurs (inscription=True), un 2e onglet permet de créer son compte
    st.markdown(CSS_CONNEXION, unsafe_allow_html=True)
    _, milieu, _ = st.columns([1, 1.4, 1])
    with milieu:
        with st.container(key="carte_connexion"):
            st.subheader(titre)
            st.write(texte)
            if inscription:
                onglet_connexion, onglet_inscription = st.tabs(["Se connecter", "Créer mon compte"])
                with onglet_connexion:
                    bloc_connexion(role)
                with onglet_inscription:
                    bloc_inscription()
            else:
                bloc_connexion(role)
            # texte d'aide lisible (st.caption est trop pâle pour nos lecteurs)
            st.markdown(f'<p style="margin:0.4rem 0 0; font-size:0.98rem; line-height:1.5; color:#3E5A94;">'
                        f'ℹ️ {aide}</p>', unsafe_allow_html=True)


def bouton_deconnexion(cle):
    if st.button("Se déconnecter", key=cle, type="secondary"):
        st.session_state.pop("utilisateur", None)
        st.rerun()
