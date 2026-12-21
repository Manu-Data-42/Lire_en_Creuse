# Page « Nous contacter » · responsable : Fatiha
# Un formulaire de message et un petit questionnaire de satisfaction.
# Les réponses sont enregistrées dans data/ (non envoyé sur GitHub) : messages.csv et questionnaire.csv
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from vues.reseau import MEDIATHEQUES

DATA = Path(__file__).parent.parent / "data"
SUJETS = ["Une question", "Suggérer un livre", "Un avis sur le service", "Autre"]
GENRES = ["Romans", "Policiers", "Histoire", "Biographies", "Vie pratique", "Grands caractères"]

CSS = """
<style>
/* bandeau d'en-tête en dégradé, comme l'accueil */
.bandeau-contact {
    position: relative; overflow: hidden;
    border-radius: 28px; padding: 2.2rem 2.6rem; margin-bottom: 1.2rem; color: #FFFFFF;
    background: linear-gradient(135deg, #1F8A80 0%, #344F8C 50%, #6E4CD3 100%);
    display: grid; grid-template-columns: 1.6fr 1fr; gap: 1.5rem; align-items: center;
}
.bandeau-contact::before {   /* grands cercles en motif */
    content: ""; position: absolute; right: -90px; top: -90px; width: 320px; height: 320px; border-radius: 50%;
    background: rgba(255,255,255,.07);
}
.bandeau-contact::after {
    content: ""; position: absolute; left: 42%; bottom: -120px; width: 220px; height: 220px; border-radius: 50%;
    background: rgba(255,255,255,.05);
}
.bandeau-contact > div { position: relative; z-index: 1; }
.bandeau-contact .or { color: #FFD08A; }
.bandeau-contact .pastilles { display: flex; flex-wrap: wrap; gap: .6rem; margin-top: 1.1rem; }
.bandeau-contact .pastilles span {
    padding: .45rem .9rem; border-radius: 999px; background: #FFFFFF; color: #344F8C; font-weight: 800; font-size: .95rem;
}
/* illustration : une enveloppe et deux bulles de discussion, dessinées en CSS */
.deco-contact { position: relative; height: 200px; max-width: 320px; margin: 0 auto; width: 100%; }
.deco-contact .lettre {
    position: absolute; left: 50px; top: 60px; width: 190px; height: 125px; border-radius: 14px;
    background: #FFFFFF; transform: rotate(-6deg); box-shadow: 0 18px 30px rgba(10,20,50,.35); overflow: hidden;
}
.deco-contact .lettre::before {   /* rabat de l'enveloppe */
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 70px;
    background: linear-gradient(160deg, #FFE4EC, #FFC9B8); clip-path: polygon(0 0, 100% 0, 50% 100%);
}
.deco-contact .lettre::after {   /* timbre */
    content: "♥"; position: absolute; right: 12px; bottom: 12px; width: 30px; height: 30px; border-radius: 6px;
    background: #FF7A5C; color: #FFFFFF; display: flex; align-items: center; justify-content: center; font-size: 15px;
}
.deco-contact .bulle {
    position: absolute; padding: .5rem .9rem; border-radius: 16px; font-weight: 800; font-size: .9rem;
    box-shadow: 0 10px 20px rgba(10,20,50,.25); white-space: nowrap;
}
.deco-contact .b1 { right: 0; top: 0; background: #F5C55B; color: #5E3E00; border-bottom-right-radius: 4px; }
.deco-contact .b2 { left: 0; top: 14px; background: #8FE0D3; color: #12524C; border-bottom-left-radius: 4px; }
@media (max-width: 640px) {
    .bandeau-contact { grid-template-columns: 1fr; padding: 1.4rem 1.2rem; border-radius: 20px; }
    .bandeau-contact h1 { font-size: 1.7rem; }
    .deco-contact { display: none; }
}
.bandeau-contact .surtitre { font-size: .85rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }
.bandeau-contact h1 { margin: .4rem 0; padding: 0; font-size: 2.3rem; color: #FFFFFF; }
.bandeau-contact p { margin: 0; font-size: 1.1rem; }

/* titres de bloc avec une icône dans une pastille */
.titre-bloc { display: flex; align-items: center; gap: .7rem; font-size: 1.35rem; font-weight: 700;
              color: #2B3F6B; margin-bottom: .6rem; }
.titre-bloc .icone { width: 2.4rem; height: 2.4rem; border-radius: 12px; display: inline-flex;
                     align-items: center; justify-content: center; font-size: 1.2rem; }

/* 1. votre message : carte blanche */
.st-key-bloc_message { background: #FFFFFF; border: 1px solid #DCE4F2; border-radius: 24px; padding: 1.4rem 1.6rem; }
.st-key-bloc_message .icone { background: #E4ECFA; }

/* 2. questionnaire : violet clair, réponses choisies en violet */
.st-key-bloc_avis { background: #F4F0FE; border: 1px solid #E2D8FC; border-radius: 24px; padding: 1.4rem 1.6rem; }
.st-key-bloc_avis .icone { background: #FFFFFF; }
.st-key-bloc_avis button[data-testid="stBaseButton-pillsActive"],
.st-key-bloc_avis button[data-testid="stBaseButton-segmented_controlActive"] {
    background: #7A5BD6; border-color: #7A5BD6; color: #FFFFFF;
}
.st-key-bloc_avis button[data-testid="stBaseButton-pillsActive"] p,
.st-key-bloc_avis button[data-testid="stBaseButton-segmented_controlActive"] p { color: #FFFFFF; font-weight: 700; }

/* 3. venez nous voir : turquoise clair */
.st-key-bloc_venir { background: #E6F6F4; border: 1px solid #C5EAE5; border-radius: 24px; padding: 1.4rem 1.6rem; }
.st-key-bloc_venir .icone { background: #FFFFFF; }
.st-key-bloc_venir button p { color: #1F6F69 !important; font-weight: 700; }

/* boutons d'envoi */
[class*="st-key-bloc_"] button[data-testid="stBaseButton-primaryFormSubmit"] {
    min-height: 52px; padding: 0 2rem; background: #3E5A94; border: none; font-weight: 700;
}
.st-key-bloc_avis button[data-testid="stBaseButton-primaryFormSubmit"] { background: #6A4BC4; }
</style>
"""


def html(code):
    st.markdown(code, unsafe_allow_html=True)


def enregistrer(nom_fichier, ligne):
    """Ajoute une ligne au fichier CSV (le crée la première fois)."""
    fichier = DATA / nom_fichier
    pd.DataFrame([ligne]).to_csv(fichier, mode="a", index=False, header=not fichier.exists())


def aller_mediatheques():
    st.session_state["aller_a"] = "Nos médiathèques"


def titre_bloc(icone, texte):
    html(f'<div class="titre-bloc"><span class="icone">{icone}</span>{texte}</div>')


def formulaire_message():
    with st.container(key="bloc_message"):
        titre_bloc("✉️", "Votre message")
        with st.form("message", border=False):
            col_nom, col_mail = st.columns(2)
            nom = col_nom.text_input("Votre nom")
            mail = col_mail.text_input("Votre e-mail")
            sujet = st.pills("C'est à propos de…", SUJETS, default=SUJETS[0])
            mediatheque = st.selectbox("Votre médiathèque",
                                       ["Je ne sais pas"] + [m["nom"] for m in MEDIATHEQUES])
            message = st.text_area("Votre message", height=150)
            accord = st.checkbox("J'accepte que mes informations servent uniquement à répondre "
                                 "à ce message (voir « Confidentialité » en bas du menu).")
            envoye = st.form_submit_button("Envoyer", type="primary")

        if envoye:
            erreurs = []
            if not nom.strip():
                erreurs.append("votre nom")
            if "@" not in mail or "." not in mail:
                erreurs.append("un e-mail valide")
            if not message.strip():
                erreurs.append("votre message")
            if not accord:
                erreurs.append("votre accord pour l'utilisation de vos informations")
            if erreurs:
                st.error("Il manque " + ", ".join(erreurs) + ".")
            else:
                enregistrer("messages.csv", {
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"), "nom": nom.strip(),
                    "email": mail.strip(), "sujet": sujet or "Autre",
                    "mediatheque": mediatheque, "message": message.strip(),
                })
                st.success("Merci ! Votre message est bien envoyé. Une bibliothécaire du réseau vous répond.")


def questionnaire():
    with st.container(key="bloc_avis"):
        titre_bloc("⭐", "Le service vous a aidé ?")
        st.caption("Votre avis nous aide à l'améliorer.")
        with st.form("avis", border=False, clear_on_submit=True):
            aide = st.segmented_control("Le service vous a aidé ?", ["Oui", "Un peu", "Non"],
                                        label_visibility="collapsed")
            genres = st.pills("Quels livres aimeriez-vous voir plus ?", GENRES, selection_mode="multi")
            envoye = st.form_submit_button("Envoyer mon avis", type="primary", use_container_width=True)

        if envoye:
            if aide is None and not genres:
                st.warning("Choisissez au moins une réponse.")
            else:
                enregistrer("questionnaire.csv", {
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "aide": aide or "", "genres": " | ".join(genres),
                })
                st.success("Merci pour votre avis !")


def venez_nous_voir():
    with st.container(key="bloc_venir"):
        titre_bloc("📍", "Ou venez nous voir")
        st.write("Cinq médiathèques vous accueillent près de chez vous.")
        # numéro fictif : plage 05 36 49 réservée par l'Arcep aux œuvres de fiction, attribuée à personne
        html('<p>Téléphone : <b style="font-size:1.1rem">05 36 49 23 00</b></p>')
        st.button("Voir nos médiathèques et leurs horaires", type="tertiary",
                  icon=":material/arrow_forward:", on_click=aller_mediatheques, key="vers_mediatheques")


def afficher():
    html(CSS)
    html("""
    <div class="bandeau-contact">
      <div>
        <span class="surtitre">Nous contacter</span>
        <h1>Une question, <span class="or">une idée de lecture ?</span></h1>
        <p>Écrivez-nous : une bibliothécaire du réseau vous répond.</p>
        <div class="pastilles"><span>📞 05 36 49 23 00</span><span>📍 5 médiathèques en Creuse</span></div>
      </div>
      <div class="deco-contact">
        <span class="bulle b2">Bonjour !</span>
        <span class="bulle b1">Un conseil lecture ?</span>
        <div class="lettre"></div>
      </div>
    </div>""")

    gauche, droite = st.columns([2, 1], gap="large")
    with gauche:
        formulaire_message()
    with droite:
        questionnaire()
        venez_nous_voir()
