# Page « Les coulisses du projet » · responsable : Fatiha
# Raconte le projet (équipe, client, étapes, moteur, outils, limites) et sert de support à la démo client.
import base64
from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from commun import charger_livres, charger_moteur, titre_affiche, libelles_recherche
from recommanded import fiveneighbors

DOSSIER = Path(__file__).resolve().parent.parent
OUTILS = DOSSIER / "assets" / "outils"
PHOTOS = DOSSIER / "assets" / "equipe"
DEGRADE = "linear-gradient(135deg, #1F8A80 0%, #344F8C 50%, #6E4CD3 100%)"

COULEURS_THEMES = {"roman": "#7A5BD6", "policier": "#3E5A94", "histoire": "#2A8F87",
                   "biographie": "#FF7A5C", "pratique": "#D69A1F"}
NOMS_THEMES = {"roman": "Romans", "policier": "Policiers", "histoire": "Histoire",
               "biographie": "Biographies", "pratique": "Vie pratique"}

EQUIPE = [
    ("manuel.png", "PRODUCT OWNER", "Manuel Callu"),
    ("fatiha.png", "TEAM MEMBER", "Fatiha Takbou"),
    ("florian.png", "SCRUM MASTER", "Florian Gaillard"),
    ("johann.png", "CODE REVIEWER", "Johann Lachevre"),
]

# Les 6 étapes du projet, avec leur résultat (affiché dans l'info-bulle)
ETAPES = [
    ("13 nov.", "Étude de marché", "#1F8A80",
     "Notre public : les seniors francophones. 4 Creusois sur 10 ont 60 ans et plus."),
    ("20 nov.", "Données triées", "#2A7F98",
     "De 49 067 œuvres à 5 295 livres en français, rangés en 5 genres, avec une note fiable."),
    ("4 déc.", "Indicateurs", "#3E5A94",
     "5 indicateurs, chacun calculé deux fois pour le vérifier : auteurs, longueur, rayons, notes, popularité."),
    ("11 déc.", "Moteur", "#4F55B0",
     "Pour chaque titre, 5 livres proches, testés sur une grille de 10 livres."),
    ("mi-déc.", "Données enrichies", "#6E4CD3",
     "Dates et résumés complétés, 23 doublons fusionnés, titres et résumés traduits en français."),
    ("22 déc.", "L’application", "#D9502F",
     "Les pages de l’application, créées à partir de notre maquette."),
]

# (catégorie, couleur, [(outil, rôle, logo ou pictogramme)])
OUTILS_PROJET = [
    ("CHERCHER, COLLECTER", "#1F8A80", [("Open Library", "le catalogue", "openlibrary.png"),
                                        ("BnF", "les dates", "bnf.png"),
                                        ("Google Books", "les résumés", "googlebooks.png"),
                                        ("Internet", "Insee, études", "🌐")]),
    ("PRÉPARER, CALCULER", "#2A7F98", [("Python", "le langage", "python.png"),
                                       ("pandas", "un tableur géant", "pandas.png"),
                                       ("SQL (DuckDB)", "vérifier les calculs", "duckdb.png"),
                                       ("Matplotlib", "les graphiques", "matplotlib.png")]),
    ("RECOMMANDER", "#3E5A94", [("scikit-learn", "la carte des livres", "sklearn.png"),
                                ("MADLAD", "le traducteur", "🌍"),
                                ("difflib", "la recherche tolérante", "🔎")]),
    ("MONTRER", "#6E4CD3", [("Streamlit", "cette application", "💻"),
                            ("Canva", "nos présentations", "canva.png")]),
    ("TRAVAILLER À 4", "#D9502F", [("GitHub", "le classeur commun", "github.png"),
                                   ("Notion", "le suivi des tâches", "notion.png"),
                                   ("Discord", "nos échanges", "discord.png")]),
    ("UN ASSISTANT IA", "#9A6A00", [("Claude", "code, rédaction, maquettes", "claude.png")]),
]


def html(code):
    st.markdown(code, unsafe_allow_html=True)


def image64(chemin):
    return "data:image/png;base64," + base64.b64encode(chemin.read_bytes()).decode()


def logo(fichier):
    """Logo en texte (base64) pour l'afficher dans du HTML ; un pictogramme s'il n'y a pas de logo."""
    if not fichier.endswith(".png"):
        return f'<span class="picto">{fichier}</span>'
    donnees = base64.b64encode((OUTILS / fichier).read_bytes()).decode()
    return f'<img class="logo-outil" src="data:image/png;base64,{donnees}" alt="">'


def style():
    html(f"""
    <style>
    .hero-coulisses {{
        position: relative; overflow: hidden; border-radius: 28px; padding: clamp(22px, 3vw, 34px) clamp(24px, 4vw, 44px);
        background: {DEGRADE}; color: #FFFFFF; margin-bottom: 1.5rem;
    }}
    .hero-coulisses::after {{
        content: ""; position: absolute; right: -90px; top: -90px; width: 320px; height: 320px;
        border-radius: 50%; background: rgba(255,255,255,.08);
    }}
    .hero-logo {{ position: absolute; right: clamp(24px, 4vw, 48px); top: 50%; transform: translateY(-50%); z-index: 1;
        width: 150px; background: #FFFFFF; border-radius: 26px; padding: 18px 22px; box-sizing: border-box;
        box-shadow: 0 14px 30px rgba(10,20,60,.25); }}
    .hero-logo img {{ width: 100%; display: block; }}
    .hero-coulisses .contenu {{ position: relative; z-index: 1; max-width: calc(100% - 190px); }}
    .hero-coulisses .badge {{ display: inline-block; padding: 6px 12px; border-radius: 999px;
        background: rgba(255,255,255,.16); font-size: .8rem; font-weight: 800; letter-spacing: .06em; }}
    .hero-coulisses h1 {{ color: #FFFFFF; font-size: clamp(2rem, 3.6vw, 2.8rem); line-height: 1.1; margin: 14px 0 10px; padding: 0; }}
    .hero-coulisses .or {{ color: #FFD08A; }}
    .sommaire {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px; position: relative; z-index: 1; }}
    .sommaire a {{ padding: 8px 14px; border-radius: 999px; background: #FFFFFF; color: #344F8C !important;
        font-weight: 800; font-size: .9rem; text-decoration: none; }}

    .titre-partie {{ display: flex; gap: 16px; align-items: flex-start; margin: 2.2rem 0 1rem; scroll-margin-top: 4rem; }}
    .titre-partie .num {{ flex: none; width: 46px; height: 46px; border-radius: 14px; background: {DEGRADE};
        color: #FFFFFF; font-weight: 800; font-size: 1.3rem; display: flex; align-items: center; justify-content: center; }}
    .titre-partie .eyebrow {{ font-size: .8rem; font-weight: 800; letter-spacing: .1em; color: #3E5A94; }}
    .titre-partie h2 {{ margin: 2px 0 0; padding: 0; font-size: 1.7rem; color: #1F2F5C; }}
    .titre-partie p {{ margin: 4px 0 0; color: #4A5F8C; }}

    .carte-c {{ background: #FFFFFF; border: 1px solid #E3E8F5; border-radius: 20px; padding: 18px 20px; box-sizing: border-box; }}
    .equipe {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }}
    .membre {{ text-align: center; display: flex; flex-direction: column; align-items: center; gap: 6px; }}
    .avatar {{ width: 110px; height: 110px; border-radius: 50%; padding: 4px; background: {DEGRADE}; }}
    .avatar img {{ width: 100%; height: 100%; border-radius: 50%; display: block; }}
    .membre .role {{ font-size: .75rem; font-weight: 800; letter-spacing: .08em; color: #1F8A80; }}
    .membre .apport {{ font-size: .9rem; color: #4A5F8C; }}

    .client {{ display: grid; grid-template-columns: 1.2fr 1fr; gap: 14px; }}
    .citation {{ border-radius: 20px; padding: 24px; background: {DEGRADE}; color: #FFFFFF; }}
    .citation .qui {{ font-size: .75rem; font-weight: 800; letter-spacing: .1em; color: #FFD08A; }}
    .citation .texte {{ font-size: 1.4rem; font-weight: 700; margin-top: 10px; line-height: 1.3; }}
    .chiffres {{ display: flex; flex-direction: column; gap: 10px; }}
    .chiffre {{ display: flex; gap: 14px; align-items: center; padding: 10px 18px; }}
    .chiffre b {{ font-size: 1.7rem; min-width: 84px; }}

    /* la route : 6 étapes reliées, une info-bulle au survol (ou au toucher sur téléphone) */
    .route {{ position: relative; display: flex; padding: 26px 10px 6px; }}
    .route::before {{ content: ""; position: absolute; left: 8%; right: 8%; top: 46px; height: 8px; border-radius: 6px;
        background: linear-gradient(90deg, #4FD1C5, #7EA8F7, #A78BFA); }}
    .etape {{ flex: 1; position: relative; display: flex; flex-direction: column; align-items: center; gap: 6px;
        text-align: center; cursor: pointer; outline: none; }}
    .etape .point {{ width: 44px; height: 44px; border-radius: 50%; border: 4px solid #FFFFFF; color: #FFFFFF;
        font-weight: 800; display: flex; align-items: center; justify-content: center; z-index: 1;
        box-shadow: 0 6px 14px rgba(31,47,92,.2); transition: transform .2s; }}
    .etape .date {{ font-size: .78rem; font-weight: 800; color: #3E5A94; }}
    .etape .nom {{ font-weight: 800; color: #1F2F5C; font-size: .95rem; }}
    .etape .bulle {{ position: absolute; top: 100%; left: 50%; transform: translate(-50%, 6px); width: 220px;
        background: #1F2F5C; color: #FFFFFF; border-radius: 14px; padding: 12px 14px; font-size: .88rem;
        line-height: 1.4; text-align: left; opacity: 0; pointer-events: none; transition: opacity .2s, transform .2s; z-index: 5;
        box-shadow: 0 10px 24px rgba(31,47,92,.3); }}
    .etape .bulle::before {{ content: ""; position: absolute; top: -8px; left: 50%; margin-left: -8px;
        border: 8px solid transparent; border-top: none; border-bottom-color: #1F2F5C; }}
    .etape:first-child .bulle {{ left: 0; transform: translate(0, 6px); }}
    .etape:first-child .bulle::before {{ left: 30px; }}
    .etape:last-child .bulle {{ left: auto; right: 0; transform: translate(0, 6px); }}
    .etape:last-child .bulle::before {{ left: auto; right: 22px; }}
    .etape:hover .bulle, .etape:focus .bulle {{ opacity: 1; transform: translate(-50%, 12px); }}
    .etape:first-child:hover .bulle, .etape:first-child:focus .bulle,
    .etape:last-child:hover .bulle, .etape:last-child:focus .bulle {{ transform: translate(0, 12px); }}
    .etape:hover .point, .etape:focus .point {{ transform: scale(1.15); }}
    .aide-route {{ font-size: .85rem; color: #4A5F8C; text-align: center; margin: 18px 0 0; }}

    .outils {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
    .outils .cat {{ font-size: .75rem; font-weight: 800; letter-spacing: .08em; margin-bottom: 12px; }}
    .tuiles {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .tuile {{ width: 86px; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 10px 4px;
        border-radius: 14px; background: #F6F8FC; transition: transform .2s; }}
    .tuile:hover {{ transform: translateY(-3px); }}
    .tuile span.nom {{ font-size: .75rem; font-weight: 800; color: #1F2F5C; text-align: center; line-height: 1.2; }}
    .logo-outil {{ width: 64px; height: 40px; object-fit: contain; }}
    .picto {{ height: 40px; font-size: 1.8rem; line-height: 40px; }}

    /* navigation entre les parties : pastilles numérotées en haut, Précédent / Suivant en bas */
    .st-key-nav_coulisses {{ background: #FFFFFF; border: 1px solid #E3E8F5; border-radius: 18px; padding: 10px 14px; margin-bottom: .4rem; }}
    .st-key-nav_coulisses .compteur {{ font-size: .8rem; font-weight: 800; letter-spacing: .08em; color: #3E5A94; }}
    .st-key-nav_coulisses button {{ border-radius: 999px; min-height: 40px; border: 1px solid #DCE4F2; background: #F6F8FC; padding: 0 8px; }}
    .st-key-nav_coulisses button p {{ font-size: .85rem; font-weight: 800; color: #344F8C; white-space: nowrap; }}
    .st-key-nav_coulisses button[data-testid="stBaseButton-primary"] {{ background: #6E4CD3; border-color: #6E4CD3; }}
    .st-key-nav_coulisses button[data-testid="stBaseButton-primary"] p {{ color: #FFFFFF; }}
    .st-key-nav_bas {{ margin-top: 1.6rem; }}
    .st-key-nav_bas button {{ min-height: 52px; border-radius: 14px; border: 2px solid #3E5A94; }}
    .st-key-nav_bas button p {{ font-weight: 800; color: #3E5A94; font-size: 1rem; }}
    .st-key-nav_bas button[data-testid="stBaseButton-primary"] {{ background: #FF7A5C; border-color: #FF7A5C;
        box-shadow: 0 6px 18px rgba(255,122,92,.35); }}
    .st-key-nav_bas button[data-testid="stBaseButton-primary"] p {{ color: #FFFFFF; }}
    .limites {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; }}
    .limite {{ display: flex; flex-direction: column; gap: 8px; }}
    .limite .icone {{ font-size: 1.8rem; }}
    .limite b {{ color: #1F2F5C; line-height: 1.25; }}
    .limite .pb {{ font-size: .88rem; color: #4A5F8C; flex: 1; }}
    .limite .solution {{ font-size: .85rem; font-weight: 800; color: #1F6F69; background: #E3F5F2;
        border-radius: 10px; padding: 8px 10px; }}
    .st-key-vers_mediatheques button, .st-key-vers_demo button {{
        background: #FF7A5C; border: none; border-radius: 14px; min-height: 50px;
        box-shadow: 0 6px 18px rgba(255,122,92,.35);
    }}
    .st-key-vers_mediatheques button p, .st-key-vers_demo button p {{ color: #FFFFFF !important; font-weight: 800; }}
    .st-key-vers_mediatheques button:hover, .st-key-vers_demo button:hover {{ background: #F2603F; }}
    .st-key-bloc_demo {{ border-radius: 22px; padding: 26px 30px; background: {DEGRADE}; margin-top: 1rem; }}
    .st-key-bloc_demo h3 {{ color: #FFFFFF; margin: 0; padding: 0; }}

    @media (max-width: 640px) {{
        .equipe, .outils, .limites {{ grid-template-columns: 1fr 1fr; }}
        .hero-logo {{ display: none; }}
        .st-key-nav_coulisses [data-testid="stHorizontalBlock"] {{ flex-direction: row !important; flex-wrap: wrap !important; gap: 6px !important; }}
        .st-key-nav_coulisses [data-testid="stColumn"] {{ flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }}
        .st-key-nav_coulisses [data-testid="stColumn"]:first-child {{ flex: 1 1 100% !important; }}
        .hero-coulisses .contenu {{ max-width: 100%; }}
        .client {{ grid-template-columns: 1fr; }}
        .route {{ flex-wrap: wrap; row-gap: 18px; }}
        .route::before {{ display: none; }}
        .etape {{ flex: 0 0 33%; }}
        .etape .bulle {{ width: 180px; }}
    }}
    </style>
    """)


def titre_partie(ancre, num, eyebrow, titre, sous_titre):
    html(f"""<div class="titre-partie" id="{ancre}"><span class="num">{num}</span><div>
    <div class="eyebrow">{eyebrow}</div><h2>{titre}</h2><p>{sous_titre}</p></div></div>""")


def aller(page):
    st.session_state["aller_a"] = page


# ------------------------------------------------------------------
# La carte du moteur
# ------------------------------------------------------------------
@st.cache_data
def charger_carte():
    """Les 5 269 livres placés sur un plan : la position vient du moteur de Manuel, réduite à 2 dimensions."""
    return pd.read_csv(DOSSIER / "data" / "carte_livres.csv")


def carte_du_moteur(livres):
    base, knn, X = charger_moteur()
    carte = charger_carte().merge(livres[["work_id", "titre", "titre_fr", "auteur_1", "Thème"]], on="work_id")
    carte["affiche"] = carte["titre_fr"].fillna(carte["titre"])

    libelles = libelles_recherche()
    titres = sorted(libelles, key=lambda t: libelles[t].lower())
    col_carte, col_choix = st.columns([3, 1], gap="large")
    with col_choix:
        html('<div class="eyebrow" style="font-size:.8rem; font-weight:800; color:#3E5A94;">CHOISIR UN LIVRE</div>')
        choisi = st.selectbox("Livre", titres, index=titres.index("Misery") if "Misery" in titres else 0,
                              format_func=lambda t: libelles[t], key="livre_carte", label_visibility="collapsed")
        voisins, _ = fiveneighbors(choisi, base, knn, X)
        html("<div style='margin-top:12px; font-weight:800; color:#1F2F5C;'>Ses 5 voisins</div>")
        for _, v in voisins.iterrows():
            livre = livres[livres["work_id"] == v["work_id"]].iloc[0]
            html(f"<div style='font-size:.9rem; margin-top:6px;'><span style='color:#FF7A5C;'>●</span> "
                 f"{escape(titre_affiche(livre))} <span style='color:#4A5F8C;'>· {v['match%']:.0f} %</span></div>")
        html("<div style='font-size:.8rem; color:#4A5F8C; margin-top:14px;'>Survolez un point pour voir le livre, "
             "faites glisser pour zoomer, double-cliquez pour revenir.</div>")

    fig = go.Figure()
    for theme, couleur in COULEURS_THEMES.items():
        d = carte[carte["Thème"] == theme]
        fig.add_trace(go.Scattergl(
            x=d["x"], y=d["y"], mode="markers", name=NOMS_THEMES[theme],
            marker=dict(size=5, color=couleur, opacity=0.55),
            text=d["affiche"] + "<br><span style='color:#4A5F8C'>" + d["auteur_1"].fillna("") + "</span>",
            hovertemplate="%{text}<extra></extra>"))
    depart = carte[carte["titre"] == choisi]
    proches = carte[carte["work_id"].isin(voisins["work_id"])]
    if not depart.empty:
        x0, y0 = depart["x"].iloc[0], depart["y"].iloc[0]
        for _, p in proches.iterrows():
            fig.add_trace(go.Scatter(x=[x0, p["x"]], y=[y0, p["y"]], mode="lines", showlegend=False,
                                     line=dict(color="#FF7A5C", width=2), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=proches["x"], y=proches["y"], mode="markers", name="Ses 5 voisins",
                                 marker=dict(size=12, color="#FFFFFF", line=dict(color="#FF7A5C", width=3)),
                                 text=proches["affiche"], hovertemplate="%{text}<extra></extra>"))
        fig.add_trace(go.Scatter(x=[x0], y=[y0], mode="markers", name="Le livre choisi",
                                 marker=dict(size=18, color="#FF7A5C", symbol="star", line=dict(color="#FFFFFF", width=1.5)),
                                 text=depart["affiche"], hovertemplate="%{text}<extra></extra>"))
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
                      xaxis=dict(visible=False), yaxis=dict(visible=False), dragmode="zoom",
                      legend=dict(orientation="h", y=-0.02, font=dict(size=13)),
                      hoverlabel=dict(bgcolor="#FFFFFF", font_size=13, bordercolor="#FF7A5C"))
    with col_carte:
        st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False, "scrollZoom": False})


# ------------------------------------------------------------------
def partie_equipe(livres):
    titre_partie("equipe", 1, "L’ÉQUIPE", "Data Pulse, notre cabinet",
                 "Quatre data analystes au service des organisations qui veulent mieux comprendre leur public.")
    html('<div class="equipe">' + "".join(
        f'<div class="carte-c membre"><span class="avatar"><img src="{image64(PHOTOS / f)}" alt="{n}"></span>'
        f'<span class="role">{r}</span><b style="color:#1F2F5C;">{n}</b></div>' for f, r, n in EQUIPE) + "</div>")


def partie_client(livres):
    titre_partie("client", 2, "LE CLIENT", "Le Réseau Lire en Creuse Bruyere",
                 "5 médiathèques rurales, une fréquentation qui baisse, un public senior qui lit beaucoup.")
    chiffres = [("4/10", "Creusois ont 60 ans et plus", "#1F8A80"),
                ("9/10", "habitants ne sont pas inscrits en bibliothèque", "#6E4CD3"),
                ("74 %", "des 65 ans et plus lisent régulièrement", "#3E5A94")]
    html(f"""<div class="client">
      <div class="citation"><div class="qui">MARGUERITE, 78 ANS, EN CREUSE</div>
        <div class="texte">« Je viens de finir <i>Misery</i>. Qu’est-ce que je lis maintenant&nbsp;? »</div>
        <div style="font-size:.85rem; margin-top:10px; opacity:.9;">Situation imaginée, à partir de notre étude de marché.</div></div>
      <div class="chiffres">{"".join(f'<div class="carte-c chiffre"><b style="color:{c};">{n}</b><span>{t}</span></div>' for n, t, c in chiffres)}</div>
    </div>""")
    _, col_bouton = st.columns([2, 1])
    col_bouton.button("Découvrir nos 5 médiathèques", icon=":material/arrow_forward:", key="vers_mediatheques",
                      on_click=aller, args=("Nos médiathèques",), use_container_width=True)


def partie_route(livres):
    titre_partie("route", 3, "NOTRE ROUTE", "Six étapes, comme sur un GPS",
                 "Passez la souris sur une étape (ou touchez-la) pour voir ce qu’elle a apporté.")
    route = "".join(
        f'<div class="etape" tabindex="0"><span class="point" style="background:{c};">{k}</span>'
        f'<span class="date">{d}</span><span class="nom">{n}</span><span class="bulle">{escape(r)}</span></div>'
        for k, (d, n, c, r) in enumerate(ETAPES, 1))
    html(f'<div class="carte-c" style="padding-bottom:8px;"><div class="route">{route}</div>'
         f'<p class="aide-route">📍 L’étape 6, c’est l’application que vous allez découvrir.</p></div>')


def partie_moteur(livres):
    titre_partie("moteur", 4, "LE MOTEUR", f"La carte des {len(livres):,} livres".replace(",", "\u00a0"),
                 "Chaque point est un livre, placé selon ses sujets, son genre, son auteur et son époque. "
                 "Les livres proches sur la carte se ressemblent : ce sont nos suggestions.")
    carte_du_moteur(livres)


def partie_outils(livres):
    titre_partie("outils", 5, "NOS OUTILS", "Les outils, et à quoi ils servent", "Rangés par usage. Passez la souris sur un logo pour voir son rôle.")
    cartes = []
    for categorie, couleur, outils in OUTILS_PROJET:
        lignes = '<div class="tuiles">' + "".join(
            f'<div class="tuile" title="{n} : {r}">{logo(f)}<span class="nom">{n}</span></div>' for n, r, f in outils) + "</div>"
        cartes.append(f'<div class="carte-c" style="border-top:6px solid {couleur};">'
                      f'<div class="cat" style="color:{couleur};">{categorie}</div>{lignes}</div>')
    html('<div class="outils">' + "".join(cartes) + "</div>")
    html("<div style='font-size:.85rem; color:#4A5F8C; margin-top:8px;'>L’usage de l’IA est déclaré et vérifié "
         "dans la documentation du projet (README).</div>")


def partie_suite(livres):
    titre_partie("suite", 6, "ET ENSUITE ?", "Nos limites, notre feuille de route",
                 "Ce que l’outil ne sait pas encore faire, et comment l’améliorer.")
    limites = [("🏷️", "Des sujets trop vagues", "Certaines romances se ressemblent toutes pour le moteur.",
                "Comparer aussi les résumés"),
               ("🐢", "Des couvertures lentes", "Elles viennent du serveur d’Open Library.",
                "Héberger les images au réseau"),
               ("🌍", "Des traductions fausses", "<i>Harry Potter</i> tome 1 devient « la Chambre des Secrets ».",
                "Le titre officiel via l’ISBN"),
               ("🦦", "Des couvertures manquantes", "24 livres sur 5 269 : la loutre les remplace.",
                "Les compléter (BnF, Google Books)"),
               ("📚", "Pas d’historique de prêts", "Le moteur ne connaît pas encore les goûts des lecteurs.",
                "« Ceux qui ont aimé X ont aimé Y »")]
    html('<div class="limites">' + "".join(
        f'<div class="carte-c limite"><span class="icone">{i}</span><b>{t}</b><span class="pb">{p}</span>'
        f'<span class="solution">→ {s}</span></div>' for i, t, p, s in limites) + "</div>")

    with st.container(key="bloc_demo"):
        col_texte, col_bouton = st.columns([2, 1], vertical_alignment="center")
        col_texte.markdown("### Place à la démonstration !")
        col_bouton.button("Découvrir l’application", icon=":material/arrow_forward:", key="vers_demo",
                          on_click=aller, args=("Accueil",), use_container_width=True)


PARTIES = [("① L’équipe", partie_equipe), ("② Le client", partie_client), ("③ Notre route", partie_route),
           ("④ Le moteur", partie_moteur), ("⑤ Nos outils", partie_outils), ("⑥ Et ensuite ?", partie_suite)]


def aller_partie(numero):
    st.session_state["partie_coulisses"] = numero


def navigation_haut(actuelle):
    """Les 6 parties en pastilles numérotées : on avance dans l'ordre, ou on saute directement à une partie."""
    with st.container(key="nav_coulisses"):
        cols = st.columns([1.3] + [1] * len(PARTIES), vertical_alignment="center")
        cols[0].markdown(f"<span class='compteur'>LES COULISSES · {actuelle + 1} / {len(PARTIES)}</span>",
                         unsafe_allow_html=True)
        for k, (col, (nom, _)) in enumerate(zip(cols[1:], PARTIES)):
            col.button(nom, key=f"partie_{k}", type="primary" if k == actuelle else "secondary",
                       on_click=aller_partie, args=(k,), use_container_width=True)


def navigation_bas(actuelle):
    """Précédent / Suivant, avec le nom de la partie qui vient : une transition toute prête pour l'oral."""
    with st.container(key="nav_bas"):
        col_prec, _, col_suiv = st.columns([1, 1.5, 1])
        if actuelle > 0:
            col_prec.button(f"← {PARTIES[actuelle - 1][0][2:]}", key="precedent", on_click=aller_partie,
                            args=(actuelle - 1,), use_container_width=True)
        if actuelle < len(PARTIES) - 1:
            col_suiv.button(f"{PARTIES[actuelle + 1][0][2:]} →", key="suivant", type="primary", on_click=aller_partie,
                            args=(actuelle + 1,), use_container_width=True)


def afficher():
    livres = charger_livres()
    style()

    html(f"""
    <div class="hero-coulisses">
      <div class="hero-logo"><img src="{image64(DOSSIER / 'assets' / 'logo_datapulse.png')}" alt="Logo Data Pulse"></div>
      <div class="contenu">
      <span class="badge">DATA PULSE × RÉSEAU LIRE EN CREUSE</span>
      <h1>Les coulisses du projet<br><span class="or">« Que lire ensuite ? »</span></h1>
      <div style="font-size:1.1rem; max-width:640px; position:relative; z-index:1;">
        Comment quatre data analystes ont construit le libraire numérique du réseau.</div>
      </div>
    </div>""")

    tout_voir = st.toggle("Tout voir sur une page", key="coulisses_tout_voir")
    if tout_voir:
        for _, partie in PARTIES:
            partie(livres)
        return

    actuelle = st.session_state.get("partie_coulisses", 0)
    navigation_haut(actuelle)
    PARTIES[actuelle][1](livres)
    navigation_bas(actuelle)
