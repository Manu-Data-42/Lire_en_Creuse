# Page « Espace professionnel » · tableau de bord du catalogue · responsable : Johann
# Accès réservé aux comptes « pro » (voir connexion.py et data/accounts.csv)
import io
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from matplotlib.colors import LinearSegmentedColormap, PowerNorm

from commun import charger_livres, PALETTE
from connexion import est_connecte, formulaire_connexion, bouton_deconnexion, utilisateur
from vues import comptes

BLEU_TEXTE = "#2B3F6B"
FOND_CARTE = "#EAF0FA"  # teinte très légère des cartes

# format et polices communs à tous les visuels
FORMAT = (6, 4.3)
STYLE = {
    "font.size": 10,
    "text.color": BLEU_TEXTE,
    "axes.labelcolor": BLEU_TEXTE,
    "xtick.color": BLEU_TEXTE,
    "ytick.color": BLEU_TEXTE,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
}
TAILLE_TITRE = 13
TAILLE_NOTE = 8
HAUT = 0.84  # le contenu de chaque graphique commence à la même hauteur

# cartes : fond teinté pour tous les conteneurs dont le nom commence par « carte_ »,
# et libellé + chiffre des KPI centrés dans le cadre
CSS_PAGE = f"""
<style>
[class*="st-key-carte_"] {{
    background-color: {FOND_CARTE};
    border-radius: 0.5rem;
}}
[data-testid="stMetric"] {{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    width: 100%;
}}
[data-testid="stMetricLabel"] {{
    display: flex;
    justify-content: center;
    width: 100%;
}}
[data-testid="stMetricValue"] {{
    display: flex;
    justify-content: center;
    width: 100%;
}}
/* badge au-dessus de chaque graphique : le thème choisi, ou « Tous les thèmes » */
.badge {{
    display: inline-block;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
}}
.badge-filtre {{ background: #E4ECFA; color: #3E5A94; }}
.badge-tout {{ background: #EEE8FD; color: #6A4BC4; }}
/* titre d'action : toujours la hauteur de 2 lignes, pour que les cartes d'une rangée soient alignées */
.titre-action {{ font-size: 1.05rem; font-weight: 700; color: {BLEU_TEXTE}; margin: 0.35rem 0 0.2rem;
                 line-height: 1.35; height: 2.7em; overflow: hidden;
                 display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }}
.groupe-kpi {{ font-size: 0.85rem; font-weight: 700; letter-spacing: 0.06em;
               text-transform: uppercase; color: #4A5F8C; margin-bottom: 0.25rem; }}
</style>
"""


def carte(nom):
    # un cadre avec bordure ; le nom permet au CSS de lui appliquer le fond teinté
    return st.container(border=True, key=f"carte_{nom}")


def nouvelle_figure(titre):
    # même format, même titre à gauche pour tous les visuels
    fig, ax = plt.subplots(figsize=FORMAT)
    fig.suptitle(titre, x=0.02, ha="left", fontsize=TAILLE_TITRE, fontweight="bold")
    return fig, ax


def terminer(fig, gauche=0.1, droite=0.97, bas=0.1):
    # marges fixes : même haut pour tous, gauche et bas adaptés à chaque graphique
    fig.subplots_adjust(left=gauche, right=droite, top=HAUT, bottom=bas)
    return fig


def afficher_figure(fig):
    # pas de bbox_inches="tight" : toutes les images gardent exactement le même format
    buf = io.BytesIO()
    fig.savefig(buf, format="png", transparent=True, dpi=200)
    plt.close(fig)
    st.image(buf, use_container_width=True)


def graphique_engagement(livres, nb_livres=8):
    # les livres avec le plus d'engagements (déjà lu + en cours + veut lire)
    top = livres.copy()
    top["total"] = top["nb_deja_lu"] + top["nb_en_cours"] + top["nb_veut_lire"]
    top = top.nlargest(nb_livres, "total")

    # les auteurs sont sur 3 colonnes : on les regroupe en un seul texte
    top["auteurs"] = top[["auteur_1", "auteur_2", "auteur_3"]].apply(
        lambda ligne: ", ".join(ligne.dropna()), axis=1
    )
    top["titre_court"] = top["titre"].apply(lambda t: textwrap.shorten(t, width=26, placeholder="…"))
    top["auteur_court"] = top["auteurs"].apply(lambda a: textwrap.shorten(a, width=28, placeholder="…"))
    positions = range(len(top))

    # 2 panneaux qui partagent l'axe des livres
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=FORMAT, sharey=True,
        gridspec_kw={"width_ratios": [3, 1.2], "wspace": 0.05},
    )
    fig.suptitle("Livres avec le plus d'engagement", x=0.02, ha="left",
                 fontsize=TAILLE_TITRE, fontweight="bold")

    # panneau de gauche : engagements empilés, total écrit au bout
    gauche = None
    composantes = [
        ("nb_deja_lu", PALETTE[4], "déjà lu"),
        ("nb_en_cours", PALETTE[1], "en cours"),
        ("nb_veut_lire", PALETTE[3], "veut lire"),
    ]
    for colonne, couleur, nom in composantes:
        ax1.barh(positions, top[colonne], left=gauche, height=0.55, color=couleur, label=nom)
        gauche = top[colonne] if gauche is None else gauche + top[colonne]
    decalage = top["total"].max() * 0.012
    for i, total in zip(positions, top["total"]):
        ax1.text(total + decalage, i, f"{total:,}".replace(",", " "), va="center", fontsize=9)
    ax1.set_xlim(0, top["total"].max() * 1.2)
    ax1.set_title("Engagements", loc="left", fontsize=10, fontweight="bold")
    ax1.legend(loc="upper left", bbox_to_anchor=(0, -0.02), ncol=3, frameon=False, fontsize=9)

    # panneau de droite : éditions en "sucettes" (un trait + un point)
    ax2.hlines(positions, 0, top["nb_editions"], color=PALETTE[2], linewidth=2)
    ax2.scatter(top["nb_editions"], positions, color=PALETTE[2], s=50, zorder=3)
    decalage2 = top["nb_editions"].max() * 0.06
    for i, n in zip(positions, top["nb_editions"]):
        ax2.text(n + decalage2, i, str(n), va="center", fontsize=9)
    ax2.set_xlim(0, top["nb_editions"].max() * 1.35)
    ax2.set_title("Éditions", loc="left", fontsize=10, fontweight="bold")

    # mise en forme commune
    ax1.set_yticks(list(positions))
    ax1.invert_yaxis()
    for ax in (ax1, ax2):
        ax.set_xticks([])
        ax.tick_params(axis="y", length=0)
        ax.spines[["top", "right", "bottom", "left"]].set_visible(False)

    # étiquettes à gauche : titre, puis auteur en italique d'une autre couleur
    ax1.set_yticklabels([])
    for i, titre, auteur in zip(positions, top["titre_court"], top["auteur_court"]):
        ax1.text(-0.01, i - 0.15, titre, transform=ax1.get_yaxis_transform(),
                 ha="right", va="center", fontsize=9)
        ax1.text(-0.01, i + 0.15, auteur, transform=ax1.get_yaxis_transform(),
                 ha="right", va="center", fontsize=8, color=PALETTE[0], style="italic")

    # les étiquettes de gauche sont des textes libres : on réserve la place à la main
    return terminer(fig, gauche=0.30, droite=0.97, bas=0.12)


def graphique_repartition(livres):
    repartition = livres["Thème"].value_counts()

    fig, ax = nouvelle_figure("Répartition par thème")
    ax.pie(
        repartition,
        colors=PALETTE,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.35},
        autopct="%1.0f%%",
        pctdistance=1.15,
        textprops={"fontsize": 9},
    )
    ax.legend(
        [f"{theme} : {nb} livres" for theme, nb in repartition.items()],
        loc="center left",
        bbox_to_anchor=(1.0, 0.5),
        frameon=False,
        fontsize=9,
    )
    return terminer(fig, gauche=0.04, droite=0.58, bas=0.08)


def graphique_decennies(livres, nb_auteurs=10):
    annee = "annee_premiere_publication_clean"

    # 1) une ligne par couple (livre, auteur) : les 3 colonnes auteur deviennent une seule
    auteurs_longs = (
        livres.melt(id_vars=["work_id", annee],
                    value_vars=["auteur_1", "auteur_2", "auteur_3"], value_name="auteur")
        .dropna(subset=["auteur"])
        .drop_duplicates(["work_id", "auteur"])
    )

    # 2) pour chaque auteur : nombre de livres, dont nombre de livres datés
    activite = (
        auteurs_longs.groupby("auteur")
        .agg(nb_livres=("work_id", "nunique"), nb_livres_dates=(annee, "count"))
        .reset_index()
        .sort_values(["nb_livres", "auteur"], ascending=[False, True])
    )
    top = activite.head(nb_auteurs)
    top_auteurs = top["auteur"].tolist()

    # 3) leurs livres datés à partir de 1900, avec la décennie de publication (1974 -> 1970)
    base = auteurs_longs[auteurs_longs["auteur"].isin(top_auteurs)].dropna(subset=[annee]).copy()
    base = base[base[annee] >= 1900]
    base["decennie"] = (base[annee].astype("int64") // 10) * 10

    # 4) matrice auteur x décennie : nombre de livres datés (0 si aucun)
    matrice = base.pivot_table(index="auteur", columns="decennie", values="work_id",
                               aggfunc="count", fill_value=0)
    toutes_decennies = range(matrice.columns.min(), matrice.columns.max() + 10, 10)
    matrice = matrice.reindex(index=top_auteurs, columns=toutes_decennies, fill_value=0)

    # 5) libellés : nom (livres datés / livres au total)
    infos = top.set_index("auteur").loc[matrice.index]
    etiquettes = [f"{nom} ({d}/{t})" for nom, d, t in
                  zip(infos.index, infos["nb_livres_dates"], infos["nb_livres"])]

    # 6) graphique : les cases à 0 sont masquées
    valeurs = matrice.values
    cmap = LinearSegmentedColormap.from_list("lire_en_creuse", ["#D6E4FC", PALETTE[0], "#1F2F55"])
    fig, ax = nouvelle_figure("Livres datés par décennie, auteurs les plus présents")
    norme = PowerNorm(gamma=0.7, vmin=0, vmax=valeurs.max())
    ax.imshow(np.ma.masked_where(valeurs == 0, valeurs), cmap=cmap, norm=norme, aspect="auto")

    # le nombre écrit dans chaque case : sombre sur les cases claires, blanc sur les foncées
    for i in range(valeurs.shape[0]):
        for j in range(valeurs.shape[1]):
            if valeurs[i, j] > 0:
                r, g, b, _ = cmap(norme(valeurs[i, j]))
                clair = 0.299 * r + 0.587 * g + 0.114 * b > 0.55
                ax.text(j, i, str(valeurs[i, j]), ha="center", va="center", fontsize=9,
                        color=BLEU_TEXTE if clair else "white")

    ax.set_xticks(range(len(matrice.columns)))
    ax.set_xticklabels([f"{d}" for d in matrice.columns], rotation=90)
    ax.set_yticks(range(len(etiquettes)))
    ax.set_yticklabels(etiquettes)

    # traits blancs entre les cases
    ax.set_xticks(np.arange(-0.5, valeurs.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, valeurs.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1)
    ax.tick_params(which="both", length=0)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    return terminer(fig, gauche=0.38, droite=0.97, bas=0.16)


def graphique_auteurs_top50(livres, nb_top=50):
    # les 50 livres les mieux notés (note moyenne pondérée)
    meilleurs = livres.nlargest(nb_top, "moy_pondere")

    # une ligne par couple (livre, auteur), puis le nombre de livres par auteur
    auteurs_longs = (
        meilleurs.melt(id_vars="work_id", value_vars=["auteur_1", "auteur_2", "auteur_3"],
                       value_name="auteur")
        .dropna(subset=["auteur"])
        .drop_duplicates(["work_id", "auteur"])
    )
    nb_par_auteur = auteurs_longs["auteur"].value_counts()

    # on affiche les auteurs qui ont au moins 2 livres, les autres sont résumés en une phrase
    affiches = nb_par_auteur[nb_par_auteur >= 2]
    nb_autres = (nb_par_auteur == 1).sum()
    positions = range(len(affiches))

    fig, ax = nouvelle_figure(f"Livres par auteur dans le top {nb_top}")
    couleurs = [PALETTE[2] if i == 0 else PALETTE[0] for i in positions]
    ax.barh(positions, affiches.values, color=couleurs, height=0.65)
    for i, n in zip(positions, affiches.values):
        ax.text(n + affiches.max() * 0.02, i, str(n), va="center", fontsize=10, fontweight="bold")
    ax.set_yticks(list(positions))
    ax.set_yticklabels(affiches.index)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)

    # deux notes en bas de la figure, l'une au-dessus de l'autre
    fig.text(0.98, 0.065, f"+ {nb_autres} autres auteurs, 1 livre chacun",
             ha="right", va="bottom", fontsize=TAILLE_NOTE, color=PALETTE[0])
    fig.text(0.98, 0.015, "Un livre à plusieurs auteurs compte pour chacun",
             ha="right", va="bottom", fontsize=TAILLE_NOTE, color=PALETTE[0], style="italic")
    return terminer(fig, gauche=0.28, droite=0.95, bas=0.16)


def graphique_pages(livres, annee_min=1950, min_livres=5):
    annee = "annee_premiere_publication_clean"

    # médiane des pages par année de publication, seulement si l'année a assez de livres
    base = livres.dropna(subset=[annee, "nb_pages_median"])
    base = base[base[annee] >= annee_min]
    par_annee = base.groupby(annee).agg(pages=("nb_pages_median", "median"), nb=("work_id", "count"))
    par_annee = par_annee[par_annee["nb"] >= min_livres]

    # toutes les années, même sans données, pour que le lissage sur 5 ans soit juste
    premiere, derniere = int(base[annee].min()), int(base[annee].max())
    par_annee = par_annee.reindex(range(premiere, derniere + 1))
    tendance = par_annee["pages"].rolling(5, center=True, min_periods=3).mean()
    milieu = (premiere + derniere) / 2

    fig, ax = nouvelle_figure("Médiane de pages par année de publication")
    ax.scatter(par_annee.index, par_annee["pages"], s=18, color=PALETTE[3], alpha=0.6)
    ax.plot(tendance.index, tendance.values, color=PALETTE[0], linewidth=2.5)

    # le pic et le creux de la tendance ; l'étiquette s'aligne à droite si le point est à droite
    for annee_pt, decalage in [(tendance.idxmax(), (0, 18)), (tendance.idxmin(), (0, -26))]:
        valeur = tendance[annee_pt]
        ax.scatter([annee_pt], [valeur], color=PALETTE[2], s=60, zorder=3)
        ax.annotate(f"{valeur:.0f} pages en {int(annee_pt)}", (annee_pt, valeur),
                    xytext=decalage, textcoords="offset points",
                    ha="right" if annee_pt > milieu else "center",
                    fontsize=9, fontweight="bold", color=PALETTE[2])

    ax.set_ylabel("Pages (médiane)")
    ax.grid(axis="y", color="white", linewidth=1)
    ax.spines[["top", "right"]].set_visible(False)

    # deux notes en bas de la figure, l'une au-dessus de l'autre
    fig.text(0.98, 0.065, "Courbe : moyenne glissante sur 5 ans",
             ha="right", va="bottom", fontsize=TAILLE_NOTE, color=PALETTE[0])
    fig.text(0.98, 0.015, f"Points : années avec au moins {min_livres} livres",
             ha="right", va="bottom", fontsize=TAILLE_NOTE, color=PALETTE[0], style="italic")
    return terminer(fig, gauche=0.12, droite=0.97, bas=0.2)


def graphique_themes_lecteurs(livres):
    # pour chaque thème : sa part des livres et sa part des lecteurs cumulés,
    # triés par écart (les thèmes les plus demandés par rapport au catalogue en haut)
    par_theme = livres.groupby("Thème").agg(
        nb_livres=("work_id", "count"), nb_lecteurs=("nb_lecteurs", "sum")
    )
    parts = par_theme / par_theme.sum() * 100
    parts["ecart"] = parts["nb_lecteurs"] - parts["nb_livres"]
    parts = parts.sort_values("ecart", ascending=False)
    positions = np.arange(len(parts))
    maxi = parts[["nb_livres", "nb_lecteurs"]].max().max()

    fig, ax = nouvelle_figure("Catalogue et lecteurs par thème")

    # un trait entre les deux points : sa longueur = l'écart
    ax.hlines(positions, parts["nb_livres"], parts["nb_lecteurs"], color=PALETTE[7], linewidth=4, zorder=1)
    ax.scatter(parts["nb_livres"], positions, color=PALETTE[0], s=90, zorder=3, label="part des livres")
    ax.scatter(parts["nb_lecteurs"], positions, color=PALETTE[2], s=90, zorder=3,
               label="part des lecteurs cumulés")

    # l'écart écrit à droite : violet si les lecteurs sont plus nombreux que les livres, bleu sinon
    ax.set_xlim(0, maxi * 1.35)
    for i, ecart in enumerate(parts["ecart"]):
        ax.text(1.0, i, f"{ecart:+.0f} pts".replace("-", "−"), transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=10, fontweight="bold",
                color=PALETTE[2] if ecart > 0 else PALETTE[0])
    ax.text(1.0, 1.02, "Écart (lecteurs − livres)", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=TAILLE_NOTE, color=PALETTE[0], style="italic")

    ax.set_yticks(positions)
    ax.set_yticklabels(parts.index)
    ax.invert_yaxis()
    ax.set_xticks(range(0, int(maxi) + 1, 20))
    ax.xaxis.set_major_formatter(lambda valeur, _: f"{valeur:.0f} %")
    ax.grid(axis="x", color="white", linewidth=1)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.1), ncol=2, frameon=False, fontsize=9)
    return terminer(fig, gauche=0.2, droite=0.95, bas=0.16)


# ---------------------------------------------------------------------------
# Ajouts de la version « maquette » : filtre, titres d'action, connexion.
# Les fonctions graphique_* ci-dessus ne sont pas modifiées.
# ---------------------------------------------------------------------------

NOMS_THEMES = {"roman": "Romans", "policier": "Policiers", "histoire": "Histoire",
               "biographie": "Biographies", "pratique": "Vie pratique"}

SUIT_FILTRE, TOUT_CATALOGUE = "filtre", "tout"


def nom_theme(theme):
    return NOMS_THEMES.get(theme, str(theme).capitalize())


def nombre(n):
    return f"{n:,}".replace(",", " ")


def auteurs_par_livre(livres):
    # une ligne par couple (livre, auteur), comme dans les graphiques
    return (livres.melt(id_vars="work_id", value_vars=["auteur_1", "auteur_2", "auteur_3"],
                        value_name="auteur")
            .dropna(subset=["auteur"]).drop_duplicates(["work_id", "auteur"]))


# Titres d'action : la phrase dit ce qu'il faut retenir, elle se recalcule avec le filtre.
# Si le calcul échoue (trop peu de livres), on garde un titre neutre.

def titre_repartition(livres):
    parts = livres["Thème"].value_counts(normalize=True)
    return f"Les {nom_theme(parts.index[0]).lower()} font {parts.iloc[0]:.0%} du catalogue".replace("%", " %")


def titre_decennies(livres):
    top = auteurs_par_livre(livres)["auteur"].value_counts().index[:2]
    return f"{top[0]} et {top[1]}, les auteurs les plus présents"


def titre_engagement(livres):
    total = livres["nb_deja_lu"] + livres["nb_en_cours"] + livres["nb_veut_lire"]
    return f"{livres.loc[total.idxmax(), 'titre']}, le livre le plus suivi par les lecteurs"


def titre_themes_lecteurs(livres):
    par_theme = livres.groupby("Thème").agg(livres=("work_id", "count"), lecteurs=("nb_lecteurs", "sum"))
    ecart = (par_theme / par_theme.sum())["lecteurs"] - (par_theme / par_theme.sum())["livres"]
    return f"{nom_theme(ecart.idxmax())} : plus lu que sa place au catalogue"


def titre_pages(livres):
    annee = livres["annee_premiere_publication_clean"]
    avant = livres.loc[annee.between(1950, 1979), "nb_pages_median"].median()
    apres = livres.loc[annee >= 2000, "nb_pages_median"].median()
    sens = "plus longs" if apres > avant else "plus courts"
    return f"Les livres récents sont {sens} : {apres:.0f} pages depuis 2000, {avant:.0f} avant 1980"


def titre_top50(livres, nb_top=50):
    compte = auteurs_par_livre(livres.nlargest(nb_top, "moy_pondere"))["auteur"].value_counts()
    return f"{compte.index[0]}, {compte.iloc[0]} livres parmi les {nb_top} mieux notés"


def bloc_graphique(cle, fonction_titre, titre_neutre, fonction_graphique, livres, portee, aide, theme):
    # une carte = un badge (si un thème est choisi) + un titre d'action + le graphique de Johann
    # badge : le nom du thème sur les graphiques qui changent, « Tous les thèmes » sur les autres
    with carte(cle):
        if theme in (None, "Tous"):
            badge = ""
        elif portee == SUIT_FILTRE:
            badge = f'<span class="badge badge-filtre">{nom_theme(theme)}</span>'
        else:
            badge = '<span class="badge badge-tout">Tous les thèmes</span>'
        try:
            titre = fonction_titre(livres)
        except Exception:
            titre = titre_neutre
        st.markdown(f'{badge}<p class="titre-action">{titre}</p>', unsafe_allow_html=True)
        try:
            afficher_figure(fonction_graphique(livres))
        except Exception:
            plt.close("all")
            st.info("Pas assez de livres dans ce thème pour tracer ce graphique.")
        # chaque carte a sa ligne « Comment lire ce graphique » : toutes les cartes ont la même hauteur
        st.caption("Comment lire ce graphique", help=aide)


def afficher():
    # 1) accès réservé : sans connexion « pro », on montre seulement la carte de connexion
    if not est_connecte("pro"):
        formulaire_connexion(
            "pro", "Espace professionnel",
            "Réservé aux équipes des médiathèques du réseau.",
            "Pas d'accès ? Demandez-le à la coordination du réseau.",
        )
        return

    livres = charger_livres()
    st.markdown(CSS_PAGE, unsafe_allow_html=True)

    # 2) en-tête : titre à gauche, compte connecté à droite
    gauche, droite = st.columns([4, 1], vertical_alignment="bottom")
    with gauche:
        st.caption("ESPACE PROFESSIONNEL")
        st.title("Tableau de bord du catalogue")
        st.caption("Ce que contient le catalogue du réseau, et ce que les lecteurs en font.")
    with droite:
        st.caption(f"Connecté : {utilisateur()['identifiant']}")
        bouton_deconnexion("deconnexion_pro")

    # 3) filtre par thème : il s'applique aux KPI et aux graphiques marqués « Suit le filtre »
    themes = ["Tous"] + sorted(livres["Thème"].dropna().unique())
    choix = st.pills("Filtrer par thème", themes, default="Tous",
                     format_func=lambda t: t if t == "Tous" else nom_theme(t), key="filtre_theme")
    livres_f = livres if choix in (None, "Tous") else livres[livres["Thème"] == choix]

    # 4) les KPI, en deux groupes
    nb_auteurs = livres_f[["auteur_1", "auteur_2", "auteur_3"]].stack().nunique()
    part_resume = livres_f["resume"].notna().mean() * 100
    nb_lecteurs = livres_f["nb_lecteurs"].sum()
    nb_notes = livres_f["nb_notes"].sum()

    catalogue, audience = st.columns([2, 1], gap="large")
    with catalogue:
        st.markdown('<p class="groupe-kpi">Le catalogue</p>', unsafe_allow_html=True)
        cols = st.columns(4)
        with cols[0], carte("kpi_livres"):
            st.metric("Livres", nombre(len(livres_f)))
        with cols[1], carte("kpi_auteurs"):
            st.metric("Auteurs", nombre(nb_auteurs))
        with cols[2], carte("kpi_pages"):
            st.metric("Pages (médiane)", f"{livres_f['nb_pages_median'].median():.0f}")
        with cols[3], carte("kpi_resume"):
            st.metric("Avec résumé", f"{part_resume:.1f} %".replace(".", ","))
    with audience:
        st.markdown('<p class="groupe-kpi">Les lecteurs (source Open Library)</p>', unsafe_allow_html=True)
        cols = st.columns(2)
        with cols[0], carte("kpi_lecteurs"):
            st.metric("Lectures cumulées", f"{nb_lecteurs / 1_000_000:.1f} M".replace(".", ","),
                      help=f"{nombre(nb_lecteurs)} lecteurs, un lecteur est compté pour chaque livre")
        with cols[1], carte("kpi_note"):
            st.metric("Note moyenne", f"{livres_f['moy_pondere'].mean():.2f} / 5".replace(".", ","),
                      help=f"Moyenne pondérée, calculée sur {nombre(nb_notes)} notes")

    # 5) les graphiques de Johann, en trois sections
    aide_repartition = ("Chaque part de l'anneau est un thème : le pourcentage est sa part dans le nombre "
                        "total de livres du catalogue. Ce graphique montre toujours tout le catalogue.")
    aide_decennies = ("Une ligne par auteur, parmi les 10 qui ont le plus de livres. Chaque case compte ses "
                      "livres publiés dans la décennie. Entre parenthèses : livres datés / livres au total.")
    aide_engagement = ("Engagements : lecteurs qui ont déjà lu le livre, qui le lisent ou qui veulent le lire "
                       "(source Open Library). À droite : le nombre d'éditions du livre.")
    aide_top50 = ("On prend les 50 livres les mieux notés (note moyenne pondérée), puis on compte combien "
                  "chaque auteur en a. Seuls les auteurs avec au moins 2 livres sont affichés.")
    aide_pages = ("Chaque point est la médiane de pages des livres publiés une année donnée "
                  "(seulement les années avec au moins 5 livres). "
                  "La courbe est une moyenne glissante sur 5 ans, qui lisse les variations.")
    aide_themes = ("Part des livres : le nombre de livres du thème divisé par le nombre total de livres.\n\n"
                   "Part des lecteurs cumulés : le nombre de lecteurs des livres du thème divisé par "
                   "le total. Un lecteur est compté pour chaque livre qu'il a, ce ne sont pas des "
                   "personnes distinctes.\n\n"
                   "Écart : part des lecteurs moins part des livres. Un écart positif signifie "
                   "que le thème est plus demandé que sa place dans le catalogue.")

    with plt.rc_context(STYLE):
        st.subheader("1 · Ce que contient le catalogue")
        g, d = st.columns(2, gap="large")
        with g:
            bloc_graphique("theme", titre_repartition, "Répartition par thème",
                           graphique_repartition, livres, TOUT_CATALOGUE, aide_repartition, choix)
        with d:
            bloc_graphique("decennies", titre_decennies, "Les auteurs les plus présents",
                           graphique_decennies, livres_f, SUIT_FILTRE, aide_decennies, choix)

        st.subheader("2 · Ce que les lecteurs aiment")
        g, d = st.columns(2, gap="large")
        with g:
            bloc_graphique("engagement", titre_engagement, "Les livres les plus suivis",
                           graphique_engagement, livres_f, SUIT_FILTRE, aide_engagement, choix)
        with d:
            bloc_graphique("themes", titre_themes_lecteurs, "Catalogue et lecteurs par thème",
                           graphique_themes_lecteurs, livres, TOUT_CATALOGUE, aide_themes, choix)

        st.subheader("3 · Comment le catalogue évolue")
        g, d = st.columns(2, gap="large")
        with g:
            bloc_graphique("pages", titre_pages, "Le nombre de pages au fil des années",
                           graphique_pages, livres_f, SUIT_FILTRE, aide_pages, choix)
        with d:
            bloc_graphique("top50", titre_top50, "Les auteurs les mieux notés",
                           graphique_auteurs_top50, livres_f, SUIT_FILTRE, aide_top50, choix)

    # 6) gestion des comptes (lecteurs et professionnels), repliée par défaut
    st.write("")
    with st.expander("Gérer les comptes", icon=":material/manage_accounts:"):
        comptes.afficher()
