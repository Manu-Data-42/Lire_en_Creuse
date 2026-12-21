# Application « Que lire ensuite ? » · Réseau Lire en Creuse Bruyere
# Lancement : streamlit run app/app.py (depuis la racine du dépôt)
from pathlib import Path

import streamlit as st
from streamlit_option_menu import option_menu

from connexion import est_connecte, utilisateur, ROLES
from vues import accueil, reseau, lecteur, contact, admin, confidentialite, messages, coulisses

ASSETS = Path(__file__).parent / "assets"

# Titre et icône de l'onglet du navigateur
st.set_page_config(page_title="Que lire ensuite ? · Lire en Creuse",
                   page_icon=str(ASSETS / "icone_lire_en_creuse_datapulse.png"),
                   layout="wide")

# - largeur maximale du contenu : le site reste lisible sur les grands écrans
# - le bloc « menu_bas » (Espace professionnel, Confidentialité) est poussé en bas du menu :
#   le bloc principal du menu prend toute la hauteur, et ce bloc prend la place libre au-dessus de lui
st.markdown("""
<style>
.block-container { max-width: 1250px; margin: auto; }
/* couvertures : un fond animé (« chargement ») s'affiche tant que l'image Open Library n'est pas arrivée */
img.couverture {
    background: linear-gradient(100deg, #E4ECFA 30%, #F7F9FD 50%, #E4ECFA 70%);
    background-size: 200% 100%; animation: chargement 1.3s ease-in-out infinite;
}
@keyframes chargement { from { background-position: 100% 0; } to { background-position: -100% 0; } }

/* « Plus de couleur » : J'aime en rose, À lire en turquoise (plein quand le livre est dans la liste) */
[class*="st-key-coeur_"] button { background: #FFE4EC; border: none; }
[class*="st-key-coeur_"] button p, [class*="st-key-coeur_"] button span { color: #D6336C !important; font-weight: 800; }
[class*="st-key-coeur_"] button[data-testid="stBaseButton-primary"] { background: #D6336C; }
[class*="st-key-coeur_"] button[data-testid="stBaseButton-primary"] p,
[class*="st-key-coeur_"] button[data-testid="stBaseButton-primary"] span { color: #FFFFFF !important; }
[class*="st-key-lire_"] button { background: #E3F5F2; border: none; }
[class*="st-key-lire_"] button p, [class*="st-key-lire_"] button span { color: #1F6F69 !important; font-weight: 800; }
[class*="st-key-lire_"] button[data-testid="stBaseButton-primary"] { background: #2A8F87; }
[class*="st-key-lire_"] button[data-testid="stBaseButton-primary"] p,
[class*="st-key-lire_"] button[data-testid="stBaseButton-primary"] span { color: #FFFFFF !important; }

/* Téléphone : les rangées de 4 ou 5 cartes de livres (avec couverture) passent à 2 cartes par ligne */
@media (max-width: 640px) {
    .block-container { padding-top: 3.5rem; }   /* moins de vide en haut de page */
    .block-container h1 { font-size: 1.9rem !important; }   /* grands titres moins envahissants */
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(4)):has(img.livre) {
        flex-direction: row !important; flex-wrap: wrap !important; gap: 10px !important;
    }
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(4)):has(img.livre) > [data-testid="stColumn"] {
        flex: 0 0 calc(50% - 5px) !important; min-width: calc(50% - 5px) !important; width: calc(50% - 5px) !important;
    }
    /* « Dans le même rayon » : cartes horizontales (couverture à gauche), donc une par ligne */
    [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]:nth-child(4)):has(.carte-rayon) > [data-testid="stColumn"]:has(.carte-rayon) {
        flex: 0 0 100% !important; min-width: 100% !important; width: 100% !important;
    }
    /* boutons J'aime / À lire : toujours côte à côte, même dans une petite carte */
    [class*="st-key-listes_"] [data-testid="stHorizontalBlock"] { flex-direction: row !important; flex-wrap: nowrap !important; }
    [class*="st-key-listes_"] [data-testid="stColumn"] { flex: 1 1 0 !important; min-width: 0 !important; width: auto !important; }
}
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
.st-key-alerte_messages button {
    width: 100%; justify-content: flex-start; background: #EEE8FD; border: none; border-radius: 14px;
    min-height: 48px; margin-bottom: 0.4rem;
}
.st-key-alerte_messages button p { color: #6A4BC4 !important; font-weight: 700; }
.st-key-alerte_messages button:hover { background: #E2D8FC; }
.st-key-connecte { background: #E3F5F2; border-radius: 14px; padding: 12px 14px 4px; gap: .2rem; margin-top: .4rem; }
.badge-connecte { color: #1F6F69; line-height: 1.5; }
.badge-connecte span { font-size: .85rem; }
.st-key-connecte button p { color: #1F6F69 !important; font-size: .85rem; text-decoration: underline; }
.st-key-taille_texte [data-testid="stButtonGroup"],
.st-key-taille_texte [data-testid="stButtonGroup"] > div { width: 100%; display: flex; }
.st-key-taille_texte button { flex: 1 1 0; min-width: 3rem; padding-left: 0.4rem; padding-right: 0.4rem; font-weight: 700; }
.st-key-taille_texte button p { overflow: visible; text-overflow: clip; white-space: nowrap; }
</style>
""", unsafe_allow_html=True)

# Taille de base du texte (toutes les tailles du site en « rem » en dépendent)
TAILLES_TEXTE = {"A": "16px", "A+": "18px", "A++": "20px"}

# Menu principal : les pages pour les lecteurs
PAGES = {
    "Accueil": ("house", accueil),
    "Nos médiathèques": ("geo-alt", reseau),
    "Mon espace lecteur": ("heart", lecteur),
    "Nous contacter": ("envelope", contact),
}

# Liens discrets en bas du menu
PAGES_BAS = {
    "Les coulisses du projet": (":material/auto_awesome:", coulisses),
    "Espace professionnel": (":material/work:", admin),
    "Confidentialité": (":material/lock:", confidentialite),
}

def se_deconnecter():
    st.session_state.pop("utilisateur", None)


def ouvrir_messages():
    """Clic sur l'alerte du menu : ouvre l'espace pro directement sur les messages."""
    st.session_state["page_bas"] = "Espace professionnel"
    st.session_state["vue_pro"] = "messages"


# Une page peut demander d'ouvrir une autre page du menu (ex. bouton « Trouver ma prochaine lecture »)
aller_a = st.session_state.pop("aller_a", None)
if aller_a is not None:
    st.session_state["page_bas"] = None

with st.sidebar:
    st.image(str(ASSETS / "logo_lire_en_creuse_datapulse.png"), use_container_width=True)
    choix = option_menu(None, list(PAGES), icons=[icone for icone, _ in PAGES.values()],
                        default_index=0, key="menu",
                        manual_select=list(PAGES).index(aller_a) if aller_a else None)

    # Taille du texte, pour nos lecteurs seniors : agrandit tout le site (le choix reste actif sur toutes les pages)
    taille = st.segmented_control("Taille du texte", list(TAILLES_TEXTE), default="A", key="taille_texte") or "A"

    # Qui est connecté : visible sur toutes les pages, avec une déconnexion en un clic
    compte = utilisateur()
    if compte:
        with st.container(key="connecte"):
            nom = compte.get('prenom') or compte['identifiant']
            st.markdown(f"<div class='badge-connecte'>👤 Connecté(e) : <b>{nom}</b><br>"
                        f"<span>Compte {ROLES.get(compte['role'], '').lower()}</span></div>",
                        unsafe_allow_html=True)
            st.button("Se déconnecter", key="deconnexion_menu", type="tertiary", icon=":material/logout:",
                      on_click=se_deconnecter)

    # Un nouveau clic dans le menu principal referme une page du bas
    if st.session_state.get("menu_precedent") != choix:
        st.session_state["page_bas"] = None
        st.session_state["menu_precedent"] = choix

    # Les liens du bas, regroupés dans un bloc que le CSS colle en bas du menu
    with st.container(key="menu_bas"):
        # alerte « messages à traiter » : visible seulement pour un compte pro connecté
        attente = messages.nb_a_traiter() if est_connecte("pro") else 0
        if attente:
            st.button(f"{attente} message{'s' if attente > 1 else ''} à traiter", key="alerte_messages",
                      icon=":material/mark_email_unread:", on_click=ouvrir_messages)
        for nom, (icone, _) in PAGES_BAS.items():
            if st.button(nom, key=f"bas_{nom}", type="tertiary", icon=icone):
                st.session_state["page_bas"] = nom
                st.session_state["vue_pro"] = "tableau"   # l'espace pro s'ouvre sur le tableau de bord

# Applique la taille du texte choisie
st.markdown(f"<style>html {{ font-size: {TAILLES_TEXTE[taille]} !important; }}</style>", unsafe_allow_html=True)

# Affiche la page choisie
page_bas = st.session_state.get("page_bas")
if page_bas:
    PAGES_BAS[page_bas][1].afficher()
else:
    PAGES[choix][1].afficher()
