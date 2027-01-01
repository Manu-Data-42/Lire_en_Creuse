# 📚 Data Pulse — Système de recommandation de livres (Réseau Lire en Creuse Bruyère)

> *« Transformer les données en idées, et les idées en impact. »*

🌐 **Application en ligne :** [lireencreuse.streamlit.app](https://lireencreuse.streamlit.app/)
🎬 **Vidéo de démonstration :** [Prez Data Pulse sur YouTube](https://www.youtube.com/watch?v=HOBhuR8496o)

## 🎯 Contexte et objectif du projet

Ce dépôt héberge les travaux du cabinet **Data Pulse** dans le cadre d'une mission de 7 semaines pour le **Réseau Lire en Creuse Bruyère**, un réseau de cinq médiathèques d'une communauté de communes rurale de la Creuse.

Face à une baisse de fréquentation (sur un territoire vieillissant où plus de 90 % des habitants ne sont pas inscrits en bibliothèque), l'objectif est de concevoir un **service numérique complémentaire au prêt classique** : un lecteur donne un livre qu'il a aimé, l'outil lui en conseille cinq autres, disponibles en français.

1. **Étude de marché territoriale :** croisement des données démographiques (Insee), d'équipements (data.gouv.fr, Observatoire de la lecture publique) et des habitudes de lecture (Baromètre CNL 2025), pour orienter le produit vers le public senior et l'offre francophone.
2. **Nettoyage et enrichissement du catalogue :** exploration d'un extrait Open Library (49 067 œuvres), sélection des ouvrages disponibles en français (`disponible_fr == 1`) dans 5 genres, fusion des doublons, puis enrichissement des dates de publication et des résumés manquants via les API BnF et Google Books. Résultat : **5 269 livres**.
3. **Indicateurs (KPI) :** calculés deux fois, en pandas et en SQL (DuckDB), pour vérifier chaque résultat.
4. **Moteur de recommandation (*cold start*) :** filtrage basé sur le contenu (`scikit-learn` : TF-IDF sur les sujets, pondération du genre, de l'auteur, de l'époque et du nombre de pages, plus proches voisins en distance cosinus). Il propose 5 livres proches sans historique utilisateur, avec au plus 2 livres d'un même auteur. Un regroupement KMeans en 50 « rayons » alimente la rubrique « Dans le même rayon ».
5. **Traduction :** titres et résumés traduits automatiquement en français (modèle `google/madlad400-3b-mt`).
6. **Restitution :** application **Streamlit** pour les lecteurs et les bibliothécaires, avec une page « Les coulisses du projet » qui sert de support de présentation.

---

## 🗂️ Architecture du dépôt

```text
Lire_en_Creuse/
├── .streamlit/
│   └── config.toml              # Thème de l'application (couleurs, police, arrondis)
├── app/                         # Application web Streamlit
│   ├── app.py                   # Point d'entrée : menu, navigation, taille du texte, indicateur de connexion
│   ├── commun.py                # Chargement des données et du moteur, fonctions partagées
│   ├── recommanded.py           # Moteur de recommandation (plus proches voisins + rayons KMeans)
│   ├── traduction.py            # Traduction automatique des titres et résumés
│   ├── connexion.py             # Connexion et création de compte (mots de passe chiffrés)
│   ├── listes.py                # Coups de cœur et liste « À lire » des lecteurs
│   ├── vues/                    # Une page = un fichier avec une fonction afficher()
│   │   ├── accueil.py           # Recherche, 5 recommandations, 4e de couverture, livre du jour
│   │   ├── reseau.py            # Nos médiathèques (carte, horaires)
│   │   ├── lecteur.py           # Mon espace lecteur
│   │   ├── contact.py           # Nous contacter et questionnaire de satisfaction
│   │   ├── coulisses.py         # Les coulisses du projet (présentation en 8 parties)
│   │   ├── admin.py             # Espace professionnel : tableau de bord du catalogue
│   │   ├── palmares.py          # Espace pro : livres préférés des lecteurs inscrits
│   │   ├── messages.py          # Espace pro : avis des lecteurs et messages à traiter
│   │   ├── comptes.py           # Espace pro : gestion des comptes
│   │   └── confidentialite.py   # Confidentialité (RGPD)
│   ├── assets/                  # Logos, photos des médiathèques, de l'équipe et logos des outils
│   ├── static/                  # Couverture par défaut (la loutre)
│   └── data/
│       ├── livres_app.csv       # Catalogue utilisé par l'application (5 269 livres)
│       ├── carte_livres.csv     # Position des livres sur la carte du moteur (page Coulisses)
│       ├── mediatheques.csv     # Adresses géocodées des 5 médiathèques
│       ├── accounts.csv         # Comptes de démonstration
│       └── listes_lecteurs.csv, messages.csv, questionnaire.csv   # Données de démonstration (fictives)
├── notebooks/                   # Exploration, nettoyage et modélisation
│   ├── NB_Data_Pulse_Lire_CreuseB2.ipynb   # Exploration et nettoyage (SQL DuckDB et pandas)
│   ├── NB_reco.ipynb            # Notebook de recommandation de l'équipe (livrable)
│   ├── NB_Moteurs.ipynb         # Moteurs de recommandation testés par l'équipe
│   └── travaux_individuels/     # Notebooks de travail de chaque membre (NB_reco_*.ipynb)
├── Documents/                   # Étude de marché et sources (Baromètre CNL 2025)
├── Guide.md                     # Guide collaborateurs : installation, données, Git
├── .env.example                 # Modèle du fichier .env (clé API Google Books)
├── .gitignore
├── requirements.txt             # Dépendances Python
└── README.md
```

**Non versionnés** (ignorés par Git, à placer en local, voir `Guide.md`) :
`Data/` (extrait Open Library brut), `donnees_propres/` (données nettoyées et caches API),
`visuels/` (exports de graphiques), `.env` (clé API), `.venv/`.

---

## 🚀 Lancer l'application

Depuis la racine du dépôt :

```bash
python -m venv .venv
source .venv/Scripts/activate     # Git Bash sous Windows
# .venv\Scripts\activate          # Invite de commandes Windows
# source .venv/bin/activate       # Mac / Linux
pip install -r requirements.txt
cp .env.example .env              # puis y mettre votre clé Google Books (facultatif pour l'application)
streamlit run app/app.py
```

L'application s'ouvre dans le navigateur. Détails de l'installation : voir `Guide.md`.

> ⏳ **L'installation peut être longue** : `requirements.txt` contient aussi les bibliothèques de traduction automatique (`torch`, `transformers`), qui pèsent plusieurs gigaoctets. Elles ne servent qu'à regénérer les traductions : l'application lit les titres et résumés déjà traduits dans `livres_app.csv`.

### Comptes de démonstration

| Espace | Identifiant | Mot de passe |
|---|---|---|
| Espace professionnel | `admin` | `admin2026` |
| Mon espace lecteur | `marguerite` | `lecture2026` |

Ces comptes servent uniquement à la démonstration. Les listes de lecteurs, les messages et les réponses au questionnaire présents dans `app/data/` sont **fictifs**.

> ℹ️ Sur le site en ligne (Streamlit Cloud), les comptes créés, les « J'aime » et les messages envoyés **s'effacent à chaque redémarrage** de l'application : le site repart des fichiers de démonstration du dépôt.

---

## 🤖 Utilisation de l'IA

Conformément aux consignes, nous indiquons les parties réalisées avec l'aide d'une IA et comment nous les avons vérifiées.
Chaque membre reste responsable de son code et peut l'expliquer.

### Application Streamlit (Fatiha · outil : Claude)

| Partie | Ce que l'IA a fait | Ce que nous avons décidé ou vérifié |
|---|---|---|
| Structure de l'app (`app.py`, `vues/`, `commun.py`) | A proposé l'organisation « une page = un fichier avec `afficher()` » | Choisie pour que chacun travaille sur son fichier sans conflit Git ; testée en local |
| Maquettes des pages | A dessiné des maquettes (accueil, médiathèques, espace pro, contact, espace lecteur, confidentialité, coulisses) | Chaque maquette a été validée par l'équipe et par le responsable de la page avant d'être codée |
| Accueil, contact, espace lecteur, connexion (`connexion.py`, `listes.py`) | A écrit une première version du code et du CSS | Testé page par page (recherche, J'aime / À lire, connexion, envoi de message) ; corrections demandées après tests (boutons illisibles, cartes non alignées, affichage sur téléphone) |
| Recherche et 4e de couverture (`accueil.py`) | A codé l'autocomplétion, la recherche tolérante aux fautes (`difflib`) et le retournement de la couverture | Testé avec des fautes de frappe (« agata cristie », « petit prinse ») et sur plusieurs livres |
| Espace pro (`admin.py`, `messages.py`, `palmares.py`) | A ajouté le filtre par thème, la connexion, le suivi des messages, le palmarès et le graphique en anneau des avis | Les 6 graphiques Python de Johann n'ont pas été modifiés (comparaison des deux versions) ; testé sur les 5 thèmes avec nos vraies données |
| Les coulisses (`coulisses.py`) | A codé la page de présentation et la carte des livres (projection t-SNE des vecteurs du moteur de Manuel) | La carte utilise le vrai moteur ; les 5 voisins affichés ont été comparés aux recommandations de l'accueil |
| Médiathèques (`reseau.py`), confidentialité | Mise en page d'après la maquette, avec l'accord de Florian | Textes relus par l'équipe ; horaires et durées de conservation inventés (client fictif) |
| Contenus « réels » | A proposé le numéro de téléphone et le texte RGPD | Numéro vérifié dans une plage réservée à la fiction par l'Arcep (05 36 49) ; texte RGPD écrit en termes simples, comme le demande la CNIL |

Les autres membres de l'équipe ont également utilisé l'IA pour leurs travaux (notebooks, moteur, traduction, graphiques) ; chacun peut expliquer et justifier son code.

**Sécurité :** aucune clé API dans le code (fichier `.env` ignoré par Git) ; mots de passe chiffrés (PBKDF2) ; les comptes de `accounts.csv` sont des comptes de démonstration.

---

## ⚠️ Limites connues

- Certains sujets Open Library sont trop vagues (notamment pour les romances) : comparer aussi les résumés améliorerait les suggestions.
- Les couvertures viennent du serveur d'Open Library, parfois lent ; 24 livres n'en ont pas (la loutre les remplace).
- La traduction automatique se trompe parfois sur les titres connus (ex. *Harry Potter* tome 1) : retrouver le titre officiel grâce à l'ISBN français serait plus fiable.
- Sans historique de prêts, le moteur ne s'appuie que sur le contenu des livres.

---

## 👥 L'équipe Data Pulse

| Membre | Rôle |
|---|---|
| Manuel Callu | Product Owner · exploration nettoyage table notes (creation note bayesienne)· moteur de recommandation, traduction |
| Fatiha Takbou | team member · exploration nettoyage table livres auteurs, Application Streamlit, enrichissement des dates de publication |
| Florian Gaillard | Scrum Master · exploration nettoyage table sujets· streamlit pages médiathèques et confidentialité | 
| Johann Lachevre | Code reviewer · exploration nettoyage table auteurs· enrichissement résumés, streamlit page espace professionnel |
