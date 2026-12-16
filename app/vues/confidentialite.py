# Page « Confidentialité » · responsable : Florian (codée par Fatiha, avec son accord)
# Écrite en mots simples, comme le demande le RGPD (article 12) : ce que le site garde vraiment.
import streamlit as st

ESSENTIEL = [
    ("1", "Le strict nécessaire",
     "Nous ne demandons que ce qui sert : un identifiant pour votre espace, un e-mail pour vous répondre.",
     "#E4ECFA", "#3E5A94"),
    ("2", "Rien n'est vendu",
     "Vos données restent au réseau. Pas de publicité, pas de partenaires commerciaux.",
     "#DDF4F1", "#1F6F69"),
    ("3", "Vous gardez la main",
     "Retirez un livre de vos listes en un clic, ou demandez la suppression de votre compte.",
     "#EEE8FD", "#6A4BC4"),
]

DONNEES = [
    ("Votre compte lecteur", "Vous connecter à votre espace (identifiant et prénom).",
     "Tant que le compte existe"),
    ("Vos coups de cœur et votre liste à lire", "Les retrouver et vous proposer des livres proches.",
     "Jusqu'à ce que vous les retiriez"),
    ("Vos messages", "Vous répondre (nom, e-mail, message).", "1 an après notre réponse"),
    ("Le questionnaire de satisfaction", "Améliorer le service. Il est anonyme.", "2 ans"),
    ("Vos recherches de livres", "Rien : elles ne sont pas enregistrées.", "Jamais conservées"),
]

DROITS = ["Voir vos données", "Les corriger", "Les supprimer", "Vous opposer à leur utilisation"]

CSS = """
<style>
.conf-grille { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 1rem; }
.conf-carte { background: #FFFFFF; border: 1px solid #DCE4F2; border-radius: 20px; padding: 1.3rem;
              display: flex; flex-direction: column; gap: .6rem; }
.conf-num { width: 44px; height: 44px; border-radius: 999px; display: flex; align-items: center;
            justify-content: center; font-weight: 700; font-size: 1.1rem; }
.conf-carte h4 { margin: 0; padding: 0; font-size: 1.1rem; color: #2B3F6B; }
.conf-carte p { margin: 0; color: #4A5F8C; line-height: 1.55; }
.conf-bloc { background: #FFFFFF; border: 1px solid #DCE4F2; border-radius: 24px; padding: 1.6rem 1.8rem; }
.conf-bloc h3, .conf-bleu h3 { margin: 0 0 .4rem; padding: 0; font-size: 1.3rem; color: #2B3F6B; }
.conf-table { display: grid; grid-template-columns: 1.1fr 1.4fr 1fr; margin-top: .6rem; }
.conf-table div { padding: .7rem .8rem; border-bottom: 1px solid #EEF2F8; line-height: 1.5; }
.conf-table .entete { font-weight: 700; border-bottom: 2px solid #DCE4F2; }
.conf-table .quoi { font-weight: 700; }
.conf-table .duree { color: #4A5F8C; }
.conf-deux { display: flex; flex-wrap: wrap; gap: 1.2rem; margin: 1.6rem 0; }
.conf-deux > div { flex: 1 1 360px; border-radius: 24px; padding: 1.5rem; }
.conf-bleu { background: #EAF0FA; }
.conf-deux ul { margin: 0; padding-left: 1.2rem; line-height: 1.8; }
.conf-pastille { display: inline-block; margin: .3rem .4rem 0 0; padding: .55rem 1rem; border-radius: 999px;
                 background: #F2F6FB; font-weight: 700; font-size: .95rem; }
.conf-pied { margin-top: 1.5rem; padding-top: 1rem; border-top: 1px solid #DCE4F2;
             font-size: .88rem; color: #4A5F8C; line-height: 1.6; }
</style>
"""


def html(code):
    st.markdown(code, unsafe_allow_html=True)


def aller_contact():
    st.session_state["aller_a"] = "Nous contacter"


def afficher():
    html(CSS)

    # en-tête, dans une colonne plus étroite : le texte reste facile à lire
    _, milieu, _ = st.columns([0.08, 1, 0.08])
    with milieu:
        st.caption("CONFIDENTIALITÉ")
        st.title("Vos données, expliquées simplement")
        st.write("Le réseau Lire en Creuse garde le moins d'informations possible, "
                 "et seulement pour vous rendre service.")

        # 1. l'essentiel en trois cartes
        st.subheader("L'essentiel en trois points")
        cartes = "".join(
            f'<div class="conf-carte"><span class="conf-num" style="background:{fond};color:{encre}">{num}</span>'
            f'<h4>{titre}</h4><p>{texte}</p></div>'
            for num, titre, texte, fond, encre in ESSENTIEL)
        html(f'<div class="conf-grille">{cartes}</div>')
        st.write("")

        # 2. le tableau : quoi, pourquoi, combien de temps
        lignes = "".join(f'<div class="quoi">{quoi}</div><div>{pourquoi}</div><div class="duree">{duree}</div>'
                         for quoi, pourquoi, duree in DONNEES)
        html(f"""
<div class="conf-bloc">
  <h3>Ce que nous gardons, et pourquoi</h3>
  <p style="margin:0;color:#4A5F8C">Chaque information a une raison d'être, et une durée.</p>
  <div class="conf-table">
    <div class="entete">Ce que nous gardons</div><div class="entete">Pour quoi faire</div>
    <div class="entete">Combien de temps</div>{lignes}
  </div>
</div>""")

        # 3. ce que nous ne faisons jamais / bon à savoir
        html("""
<div class="conf-deux">
  <div class="conf-bleu">
    <h3>Ce que nous ne faisons jamais</h3>
    <ul>
      <li>Pas de publicité, pas de cookies de pistage.</li>
      <li>Pas de revente ni de partage de vos données.</li>
      <li>Vos recherches de livres ne sont pas enregistrées.</li>
    </ul>
  </div>
  <div class="conf-bloc">
    <h3>Bon à savoir</h3>
    <p style="margin:0;line-height:1.6">Les couvertures de livres viennent du site Open Library. Pour les afficher,
    votre navigateur s'y connecte : Open Library voit alors votre adresse internet, comme pour n'importe quel site.</p>
  </div>
</div>""")

        # 4. vos droits
        with st.container(border=True):
            st.subheader("Vos droits")
            st.write("Vous pouvez à tout moment :")
            html("".join(f'<span class="conf-pastille">{droit}</span>' for droit in DROITS))
            st.write("")
            st.write("Pour le demander, écrivez-nous ou adressez-vous à l'accueil de votre médiathèque. "
                     "Nous répondons sous un mois. Si notre réponse ne vous convient pas, "
                     "vous pouvez saisir la CNIL.")
            st.button("Nous écrire", icon=":material/mail:", on_click=aller_contact, key="conf_contact")

        html("""
<div class="conf-pied">
  Responsable des données : Réseau Lire en Creuse Bruyere · Dernière mise à jour : décembre 2026<br>
  Site réalisé dans le cadre d'un projet de formation : le réseau et les comptes sont fictifs.
</div>""")
