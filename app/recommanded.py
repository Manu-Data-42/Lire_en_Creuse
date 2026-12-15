
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, normalize

# Warning une fois
def trainfiveneighbors(base, numwheigts=0.5, auteurwheigts=0.5, themewheigts=1, sujetswheigts=2.5):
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
    base["sujet_liste"] = base["sujet"].fillna("").str.strip("{}").str.replace("'", "", regex=False).str.split(", ") # ligne IA
    num = ["annee_premiere_publication_clean", "nb_pages_median"]

    num_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", MinMaxScaler())
    ])
    theme_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="Inconnu")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])
    auteur_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="Inconnu")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer(
        [
            ("num", num_pipeline, num),
            ("auteur", auteur_pipeline, ["auteur_1"]),
            ("theme", theme_pipeline, ["Thème"]),
            ("sujets", TfidfVectorizer(analyzer=lambda x: x), "sujet_liste")
        ],
        transformer_weights={
            "num": numwheigts,
            "auteur": auteurwheigts,
            "theme": themewheigts,
            "sujets": sujetswheigts,
        }
    )

    X = preprocessor.fit_transform(base)
    knn = NearestNeighbors(n_neighbors=6, metric="cosine").fit(X)
    return knn, X


def fiveneighbors(titre, base, knn, X):
    """recupere les 5 livres les plus proches d'un titre donne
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
    tables_resultats["match%"] = tables_resultats["distances"].apply(lambda x: (1 - x) * 100).round(2)
    tables_resultats["work_id"] = base["work_id"].iloc[indices[0]].values
    tables_resultats["cover_id"] = base["cover_id"].iloc[indices[0]].values
    tables_resultats["titre"] = base["titre"].iloc[indices[0]].values
    tables_resultats["auteur"] = base["auteur_1"].iloc[indices[0]].values
    tables_resultats["Thème"] = base["Thème"].iloc[indices[0]].values
    tables_resultats["resume"] = base["resume"].iloc[indices[0]].values
    tables_resultats["note_pd"] = base["moy_pondere"].iloc[indices[0]].values

    tables_resultats = tables_resultats[tables_resultats["indices"] != idx].reset_index(drop=True)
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
    kmeans5 = KMeans(n_clusters=nb_cluster, n_init="auto", random_state=42).fit(xnorm)
    nom = kmeans5.labels_
    dfnom = pd.DataFrame(nom, columns=["cluster"])
    return dfnom