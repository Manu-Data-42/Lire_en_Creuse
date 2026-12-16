# Bloc « Gérer les comptes » de l'espace professionnel · responsable : Fatiha
# Une bibliothécaire crée les comptes des lecteurs et des collègues ; les mots de passe sont hachés.
import streamlit as st

from connexion import ROLES, charger_comptes, creer_compte, supprimer_compte


def formulaire_creation():
    st.markdown("**Créer un compte**")
    with st.form("creation_compte", border=False, clear_on_submit=True):
        col_id, col_prenom = st.columns(2)
        identifiant = col_id.text_input("Identifiant", placeholder="ex. jean.dupont")
        prenom = col_prenom.text_input("Prénom", help="Affiché sur l'espace lecteur : « Bonjour … »")
        col_mdp, col_statut = st.columns(2)
        mot_de_passe = col_mdp.text_input("Mot de passe", type="password", help="Au moins 8 caractères")
        role = col_statut.radio("Statut", list(ROLES), format_func=ROLES.get, horizontal=True)
        envoye = st.form_submit_button("Créer le compte", type="primary", icon=":material/person_add:")
    if envoye:
        ok, message = creer_compte(identifiant, mot_de_passe, role, prenom)
        (st.success if ok else st.error)(message)


def liste_comptes():
    st.markdown("**Comptes existants**")
    comptes = charger_comptes()
    tableau = comptes[["identifiant", "prenom", "role"]].assign(role=comptes["role"].map(ROLES))
    st.dataframe(tableau.rename(columns={"identifiant": "Identifiant", "prenom": "Prénom", "role": "Statut"}),
                 hide_index=True, use_container_width=True)

    col_choix, col_bouton = st.columns([2, 1], vertical_alignment="bottom")
    a_supprimer = col_choix.selectbox("Supprimer un compte", comptes["identifiant"], index=None,
                                      placeholder="Choisir un identifiant")
    if col_bouton.button("Supprimer", icon=":material/delete:", disabled=a_supprimer is None,
                         use_container_width=True, key="supprimer_compte"):
        ok, message = supprimer_compte(a_supprimer)
        if ok:
            st.toast(message)
            st.rerun()
        st.error(message)


def afficher():
    st.caption("Les mots de passe ne sont jamais enregistrés en clair : seule leur empreinte est gardée.")
    gauche, droite = st.columns(2, gap="large")
    with gauche:
        formulaire_creation()
    with droite:
        liste_comptes()
