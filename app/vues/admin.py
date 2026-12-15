# Page « Le Réseau Lire en Creuse Bruyere » · responsable : Johann
import io
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from matplotlib.colors import LinearSegmentedColormap, PowerNorm

from commun import charger_livres, PALETTE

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


def afficher():
    livres = charger_livres()
    nb_livres = len(livres)
    note_moyenne = livres["moy_pondere"].mean()
    pages_mediane = livres["nb_pages_median"].median()
    nb_auteurs = livres[["auteur_1", "auteur_2", "auteur_3"]].stack().nunique()
    part_resume = livres["resume"].notna().mean() * 100
    nb_lecteurs = livres["nb_lecteurs"].sum()
    nb_notes = livres["nb_notes"].sum()

    st.title("Tableau de bord du catalogue")
    st.caption("Ce que contient la base de données Lire en Creuse")
    st.markdown(CSS_PAGE, unsafe_allow_html=True)

    # les KPI : d'abord le contenu du catalogue, puis l'audience
    col1, col2, col3, col4, col5, col6 = st.columns(6, gap="large")
    with col1:
        with carte("kpi_livres"):
            st.metric("Livres au catalogue", f"{nb_livres:,}".replace(",", " "))
    with col2:
        with carte("kpi_auteurs"):
            st.metric("Auteurs distincts", f"{nb_auteurs:,}".replace(",", " "))
    with col3:
        with carte("kpi_pages"):
            st.metric("Nombre de pages (médiane)", f"{pages_mediane:.0f}")
    with col4:
        with carte("kpi_resume"):
            st.metric("Livres avec synopsis", f"{part_resume:.1f} %".replace(".", ","))
    with col5:
        with carte("kpi_lecteurs"):
            st.metric("Lecteurs cumulés", f"{nb_lecteurs / 1_000_000:.1f} M".replace(".", ","),
                      help=f"{nb_lecteurs:,} lecteurs, un lecteur est compté pour chaque livre"
                      .replace(",", " "))
    with col6:
        with carte("kpi_note"):
            st.metric("Note moyenne pondérée", f"{note_moyenne:.2f}".replace(".", ","),
                      help=f"Calculée sur {nb_notes:,} notes".replace(",", " "))

    st.write("")

    # les visuels : rangée 1 = le contenu du catalogue, rangée 2 = l'usage et la qualité,
    # rangée 3 = les pages dans le temps et les thèmes face aux lecteurs
    with plt.rc_context(STYLE):
        gauche, droite = st.columns(2, gap="large")
        with gauche:
            with carte("theme"):
                afficher_figure(graphique_repartition(livres))
        with droite:
            with carte("decennies"):
                afficher_figure(graphique_decennies(livres))

        st.write("")

        gauche, droite = st.columns(2, gap="large")
        with gauche:
            with carte("engagement"):
                afficher_figure(graphique_engagement(livres))
        with droite:
            with carte("top50"):
                afficher_figure(graphique_auteurs_top50(livres))

        st.write("")

        gauche, droite = st.columns(2, gap="large")
        with gauche:
            with carte("pages"):
                afficher_figure(graphique_pages(livres))
                st.caption(
                    "Comment lire ce graphique",
                    help="Chaque point est la médiane de pages des livres publiés une année donnée "
                         "(seulement les années avec au moins 5 livres). "
                         "La courbe est une moyenne glissante sur 5 ans, qui lisse les variations.",
                )
        with droite:
            with carte("themes"):
                afficher_figure(graphique_themes_lecteurs(livres))
                st.caption(
                    "Comment lire ce graphique",
                    help="Part des livres : le nombre de livres du thème divisé par le nombre total de livres.\n\n"
                         "Part des lecteurs cumulés : le nombre de lecteurs des livres du thème divisé par "
                         "le total. Un lecteur est compté pour chaque livre qu'il a, ce ne sont pas des "
                         "personnes distinctes.\n\n"
                         "Écart : part des lecteurs moins part des livres. Un écart positif signifie "
                         "que le thème est plus demandé que sa place dans le catalogue.",
                )