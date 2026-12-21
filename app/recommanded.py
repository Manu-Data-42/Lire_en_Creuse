from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, normalize


# Warning une fois
def trainfiveneighbors(
    base,
    numwheigts=0.4,
    auteurwheigts=0.4,
    themewheigts=1.1,
    sujetswheigts=1.2,
):
    """entraine le modele des plus proches voisins sur le catalogue de livres
    Args:
        base (dataframe) : le dataframe contenant le catalogue de livres
        numwheigts (float) : poids des variables numeriques
        auteurwheigts (float) : poids de la variable auteur
        themewheigts (float) : poids de la variable theme
        sujetswheigts (float) : poids des sujets
    Returns :
        knn, X : le modele NearestNeighbors entraine et la matrice transformee
    """
    base["sujet_liste"] = (
        base["sujet"]
        .fillna("")
        .str.strip("{}")
        .str.replace("'", "", regex=False)
        .str.replace('"', "", regex=False)
        .str.split(", ")
        .apply(lambda lst: [s.strip() for s in lst if s.strip()])
    )  # ligne IA
    num = ["annee_premiere_publication_clean", "nb_pages_median"]

    num_pipeline = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", MinMaxScaler()),
        ]
    )
    theme_pipeline = Pipeline(
        [
            (
                "imputer",
                SimpleImputer(strategy="constant", fill_value="Inconnu"),
            ),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    auteur_pipeline = Pipeline(
        [
            (
                "imputer",
                SimpleImputer(strategy="constant", fill_value="Inconnu"),
            ),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        [
            ("num", num_pipeline, num),
            ("auteur", auteur_pipeline, ["auteur_1"]),
            ("theme", theme_pipeline, ["Thème"]),
            (
                "sujets",
                TfidfVectorizer(
                    analyzer=lambda x: x, min_df=0.01, max_df=0.85
                ),
                "sujet_liste",
            ),  # min_df exclut les mots present dans les 1% des sujets mas_df exclut les mots presents dans plus de 85% des sujets
        ],
        transformer_weights={
            "num": numwheigts,
            "auteur": auteurwheigts,
            "theme": themewheigts,
            "sujets": sujetswheigts,
        },
    )

    X = preprocessor.fit_transform(base)
    knn = NearestNeighbors(n_neighbors=11, metric="cosine").fit(X)
    return knn, X


def fiveneighbors(titre, base, knn, X):
    """recupere les 5 livres les plus proches d'un titre donne
    en limitant la sur-representation de l'auteur recherche.
    Args:
        titre (str) : le titre du livre recherche
        base (dataframe) : le dataframe contenant le catalogue de livres
        knn (NearestNeighbors) : le modele entraine
        X (matrix) : la matrice des caracteristiques
    Returns :
        tables_resultats, idx : le dataframe des 5 recommandations et l'index du livre choisi
    """
    idx = base[base["titre"] == titre].index[0]

    distances, indices = knn.kneighbors(X[idx])

    tables = pd.DataFrame({"indices": indices[0], "distances": distances[0]})

    tables_resultats = tables.copy()
    tables_resultats["match%"] = (
        tables_resultats["distances"].apply(lambda x: (1 - x) * 100).round(2)
    )
    tables_resultats["work_id"] = base["work_id"].iloc[indices[0]].values
    tables_resultats["cover_id"] = base["cover_id"].iloc[indices[0]].values
    tables_resultats["titre"] = base["titre"].iloc[indices[0]].values
    tables_resultats["auteur"] = base["auteur_1"].iloc[indices[0]].values
    tables_resultats["Thème"] = base["Thème"].iloc[indices[0]].values
    tables_resultats["resume"] = base["resume"].iloc[indices[0]].values
    tables_resultats["note_pd"] = base["moy_pondere"].iloc[indices[0]].values

    # Retire le livre recherche des resultats
    tables_resultats = tables_resultats[
        tables_resultats["indices"] != idx
    ].reset_index(drop=True)

    # Recupere le nom de l'auteur du livre recherche
    auteur = base["auteur_1"].iloc[idx]
    # Compte le nombre de fois ou l'auteur recherche apparait dans les resultats
    val_auteur = (tables_resultats["auteur"] == auteur).sum()

    # Si l'auteur apparait plus de 3 fois et qu'il y a assez de resultats,
    # on ne garde que ses 2 meilleurs matchs
    if val_auteur > 3 and len(tables_resultats) > 5:
        liste_idx = (
            tables_resultats[tables_resultats["auteur"] == auteur]
            .sort_values(by="match%", ascending=False)
            .index.tolist()
        )
        # Supprime les deux premieres occurrences de la liste (pour les conserver)
        del liste_idx[0:2]
        # Supprime de la table les autres livres de cet auteur
        tables_resultats = tables_resultats.drop(index=liste_idx)

    # On garde les 5 premiers resultats et on reindexe proprement
    tables_resultats = tables_resultats.head(5).reset_index(drop=True)

    return tables_resultats, idx


# Warning une fois
def cluster(X, nb_cluster):
    """attribue un numero de cluster a chaque ligne de la matrice X
    Args:
        X (matrix) : la matrice des caracteristiques
        nb_cluster (int) : le nombre de clusters
    Returns :
        dfnom : le dataframe contenant la colonne cluster
    """
    xnorm = normalize(X)
    kmeans5 = KMeans(
        n_clusters=nb_cluster, n_init="auto", random_state=42
    ).fit(xnorm)
    nom = kmeans5.labels_
    dfnom = pd.DataFrame(nom, columns=["cluster"])
    return dfnom


def analyser_propositions(base, knn, X):
    """Analyse la frequence de proposition des livres par le modele KNN.

    Parcourt l'ensemble du catalogue `base`, interroge le modele `knn` sur la
    matrice `X` pour chaque livre, comptabilise le nombre de fois ou chaque livre
    est recommande, puis calcule le nombre de livres proposes au moins une fois
    et ceux jamais proposes.

    Args:
        base (pd.DataFrame): Le DataFrame contenant le catalogue de livres.
        knn (NearestNeighbors): Le modele NearestNeighbors entraine.
        X (scipy.sparse.spmatrix): La matrice des caracteristiques transformees.

    Returns:
        tuple[pd.DataFrame, int, int]:
            - livres : DataFrame des livres proposes trie par `nbprop` decroissant.
            - nb_proposes : Nombre de livres proposes au moins une fois.
            - nb_non_proposes : Nombre de livres jamais proposes.
    """
    livre = {}

    for idx in base.index:
        distances, indices = knn.kneighbors(X[idx])
        res = indices[0].tolist()
        res.remove(idx)

        for i in res:
            if i not in livre:
                livre[i] = {
                    "index": i,
                    "titre": base["titre"].iloc[i],
                    "nbprop": 1,
                }
            else:
                livre[i]["nbprop"] += 1

    # Utiliser list(livre.values()) pour que les clés deviennent des colonnes
    livres = (
        pd.DataFrame(list(livre.values()))
        .sort_values("nbprop", ascending=False)
        .reset_index(drop=True)
    )

    nb_proposes = len(livres)
    nb_non_proposes = len(base) - nb_proposes

    return livres, nb_proposes, nb_non_proposes


if __name__ == "__main__":
    # Chemin absolu du dossier 'app/' où se trouve ce script
    DOSSIER_APP = Path(__file__).resolve().parent
    # Assemblage vers 'app/data/livres_app.csv'
    CHEMIN_CSV = DOSSIER_APP / "data" / "livres_app.csv"
    base = pd.read_csv(CHEMIN_CSV).reset_index(drop=True)
    knn, X = trainfiveneighbors(base)
    recos, idx = fiveneighbors(
        "Harry Potter and the Philosopher's Stone", base, knn, X
    )
    print(recos[["titre", "auteur", "match%"]])
