# Page « Nos médiathèques » · responsable : Florian
# Mise en page d'après la maquette validée : bandeau photo, histoire, citation, 5 cartes, appel à l'action
import base64
from html import escape
from pathlib import Path

import streamlit as st

from commun import charger_livres

ASSETS = Path(__file__).parent.parent / "assets"

MEDIATHEQUES = [
    {"nom": "La petite Bibliothèque", "commune": "Saint-Pardoux-le-Bois", "depuis": 1998,
     "texte": "Le local historique, celui d'Huguette.", "image": "la_petite_bibliotheque.webp",
     "horaires": ["Mercredi : 14 h – 18 h", "Samedi : 10 h – 12 h"]},
    {"nom": "Le Moulin des Livres", "commune": "Chambon-sur-Creuse", "depuis": 2004,
     "texte": "Un ancien moulin, avec un coin tisane.", "image": "Le Moulin des Livres.webp",
     "horaires": ["Mardi et jeudi : 14 h – 18 h", "Samedi : 9 h 30 – 12 h 30"]},
    {"nom": "La Maison de la Lecture", "commune": "Ladapeyre", "depuis": 2009,
     "texte": "La plus grande, avec un rayon en grands caractères.", "image": "La Maison de la Lecture.webp",
     "horaires": ["Du mardi au vendredi : 10 h – 12 h et 14 h – 18 h", "Samedi : 10 h – 17 h"]},
    {"nom": "Le Relais des Lecteurs", "commune": "Bonnat-les-Pins", "depuis": 2015,
     "texte": "Prête des livres à domicile.", "image": "Le Relais des Lecteurs.webp",
     "horaires": ["Lundi et mercredi : 9 h – 12 h", "Livraison à domicile le jeudi, sur rendez-vous"]},
    {"nom": "L'Escale", "commune": "Nouzerines", "depuis": 2021,
     "texte": "Ateliers numériques pour seniors.", "image": "L'escale.webp",
     "horaires": ["Mercredi : 14 h – 19 h", "Vendredi : 14 h – 18 h (ateliers numériques)"]},
]

HISTOIRE = [
    ("1998", "Dans le petit local d'une mairie, Huguette, bibliothécaire bénévole, prête une centaine "
             "de livres le mercredi après-midi, entre deux cafés."),
    ("2021", "D'autres communes la rejoignent. Cinq médiathèques forment aujourd'hui le réseau, "
             "et plus de 5 000 livres circulent de l'une à l'autre."),
    ("Demain", "On nous dit souvent « je ne sais plus quoi lire ». Alors nous vous aidons à trouver "
               "votre prochaine lecture, à partir d'un livre que vous avez aimé."),
]

CSS = """
<style>
.bandeau-reseau {
    position: relative; min-height: 340px; border-radius: 28px; overflow: hidden;
    display: flex; align-items: flex-end; background-size: cover; background-position: center;
}
.bandeau-reseau .voile {
    position: absolute; inset: 0;
    background: linear-gradient(90deg, rgba(31,52,98,.88) 0%, rgba(31,52,98,.6) 45%, rgba(31,52,98,0) 80%);
}
.bandeau-reseau .contenu {
    position: relative; padding: 2.5rem; max-width: 680px; color: #FFFFFF;
    display: flex; flex-direction: column; gap: .8rem;
}
.bandeau-reseau .surtitre { font-size: .85rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }
.bandeau-reseau h1 { margin: 0; padding: 0; font-size: 2.3rem; line-height: 1.15; color: #FFFFFF; }
.bandeau-reseau p { margin: 0; font-size: 1.1rem; line-height: 1.6; }
.bandeau-reseau .pastille {
    display: inline-block; margin: .2rem .4rem 0 0; padding: .4rem 1rem; border-radius: 999px;
    background: rgba(255,255,255,.18); font-size: .95rem;
}
.etape { display: flex; gap: 1.1rem; margin-bottom: 1.2rem; }
.etape .annee { flex: 0 0 72px; font-weight: 700; font-size: 1.25rem; color: #3E5A94; }
.etape p { margin: 0; font-size: 1.05rem; line-height: 1.6; }
.citation {
    background: #FFFFFF; border: 1px solid #DCE4F2; border-radius: 24px; padding: 2rem 2.2rem; margin: 1rem 0 2rem;
}
.citation .guillemet { font-size: 3rem; line-height: 1; color: #A78BFA; font-weight: 700; }
.citation blockquote { margin: 0; padding: 0; border: none; font-size: 1.35rem; line-height: 1.5; font-weight: 600; color: #2B3F6B; }
.citation figcaption { margin-top: .8rem; color: #4A5F8C; }
.grille-medias {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 1.1rem;
}
.carte-media { background: #FFFFFF; border: 1px solid #DCE4F2; border-radius: 20px; padding: .9rem;
    display: flex; flex-direction: column; gap: .4rem;
}
.carte-media img { width: 100%; aspect-ratio: 4 / 3; object-fit: cover; border-radius: 12px; }
.carte-media h4 { margin: .3rem 0 0; padding: 0; font-size: 1.05rem; color: #2B3F6B; }
.carte-media .lieu { margin: 0; font-size: .88rem; color: #4A5F8C; }
.carte-media .texte { margin: 0; font-size: .95rem; line-height: 1.5; }
.carte-media .horaires { margin-top: auto; padding-top: .6rem; border-top: 1px solid #DCE4F2; font-size: .88rem; color: #4A5F8C; }
.carte-media .horaires summary { cursor: pointer; font-weight: 700; color: #3E5A94; list-style: none; }
.carte-media .horaires summary::-webkit-details-marker { display: none; }
.carte-media .horaires summary::after { content: " ›"; display: inline-block; transition: transform .2s; }
.carte-media .horaires[open] summary::after { transform: rotate(90deg); }
.carte-media .horaires ul { margin: .35rem 0 0; padding-left: 1rem; }
.carte-media .horaires li { margin: 0; line-height: 1.45; }
.st-key-appel {
    border-radius: 24px; padding: 1.8rem 2.2rem; margin-top: 1.5rem;
    background: linear-gradient(135deg, #2A8F87 0%, #3E5A94 55%, #7A5BD6 100%);
}
.st-key-appel h3, .st-key-appel p { color: #FFFFFF; margin: 0; padding: 0; }
.st-key-appel button { background: #FFFFFF; color: #2B3F6B; border: none; font-weight: 700; min-height: 52px; }
.st-key-appel button p { color: #2B3F6B !important; font-weight: 700; }
.st-key-appel button:hover { background: #EEF3FB; }
</style>
"""


@st.cache_data
def image_base64(nom):
    # l'image en texte, pour pouvoir la mettre dans du HTML (bandeau, cartes de même hauteur)
    chemin = ASSETS / nom
    type_image = "jpeg" if chemin.suffix.lower() in (".jpg", ".jpeg") else chemin.suffix[1:].lower()
    return f"data:image/{type_image};base64," + base64.b64encode(chemin.read_bytes()).decode()


def html(code):
    st.markdown(code, unsafe_allow_html=True)


def bandeau(nb_livres):
    nb_livres = f"{nb_livres:,}".replace(",", " ")
    html(f"""
<section class="bandeau-reseau" style="background-image:url('{image_base64("theplacetobe.webp")}')">
  <div class="voile"></div>
  <div class="contenu">
    <span class="surtitre">Le réseau Lire en Creuse</span>
    <h1>Cinq médiathèques, une même envie : vous faire lire</h1>
    <p>Près de chez vous, des lieux pour emprunter, se retrouver et découvrir de nouvelles lectures.</p>
    <div>
      <span class="pastille"><b>Depuis 1998</b></span>
      <span class="pastille"><b>5</b> médiathèques</span>
      <span class="pastille"><b>{nb_livres}</b> livres en français</span>
    </div>
  </div>
</section>""")


def notre_histoire():
    texte, photo = st.columns([1.1, 1], gap="large", vertical_alignment="center")
    with texte:
        st.header("Notre histoire")
        for annee, recit in HISTOIRE:
            html(f'<div class="etape"><span class="annee">{annee}</span><p>{recit}</p></div>')
    with photo:
        html(f'<img src="{image_base64("huguette.webp")}" '
             'style="width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:20px" '
             'alt="Huguette, à l\'origine du projet, en 1999">')
        st.caption("Huguette, à l'origine du projet, 1999")


def citation():
    html("""
<figure class="citation">
  <div class="guillemet">“</div>
  <blockquote>Depuis que je suis seule, c'est ici que je retrouve du monde.
  Et Huguette me garde toujours le dernier polar !</blockquote>
  <figcaption>Marguerite, 78 ans, lectrice depuis 1999</figcaption>
</figure>""")


def nos_mediatheques():
    st.header("Nos cinq médiathèques")
    st.write("Un territoire rural, des lieux de vie proches de chez vous.")
    # les 5 cartes dans une seule grille HTML : elles ont toutes la même hauteur,
    # et passent à la ligne toutes seules sur un petit écran
    cartes = ""
    for media in MEDIATHEQUES:
        horaires = "".join(f"<li>{escape(h)}</li>" for h in media["horaires"])
        cartes += f"""
<article class="carte-media">
  <img src="{image_base64(media['image'])}" alt="{escape(media['nom'])}">
  <h4>{escape(media['nom'])}</h4>
  <p class="lieu">{escape(media['commune'])} · depuis {media['depuis']}</p>
  <p class="texte">{escape(media['texte'])}</p>
  <details class="horaires"><summary>Voir les horaires</summary><ul>{horaires}</ul></details>
</article>"""
    html(f'<div class="grille-medias">{cartes}</div>')


def aller_accueil():
    # app.py lit « aller_a » au prochain affichage et sélectionne la page dans le menu
    st.session_state["aller_a"] = "Accueil"


def appel_a_l_action():
    with st.container(key="appel"):
        texte, bouton = st.columns([3, 1.2], vertical_alignment="center")
        with texte:
            html("<h3>Vous ne savez plus quoi lire ?</h3>"
                 "<p>Donnez-nous un livre que vous avez aimé, on s'occupe du reste.</p>")
        with bouton:
            st.button("Trouver ma prochaine lecture", on_click=aller_accueil,
                      use_container_width=True, key="vers_accueil")


def afficher():
    html(CSS)
    bandeau(len(charger_livres()))
    st.write("")
    notre_histoire()
    citation()
    nos_mediatheques()
    appel_a_l_action()
