# 🤝 Guide Collaborateurs — Projet Data Pulse (`Lire_en_Creuse`)

> **Cabinet Data Pulse :** Manuel (Product Owner) • Florian (Scrum Master) • Johann (Code Reviewer & Data Analyst) • Fatiha (Data Analyst)  
> **Client :** Réseau Lire Creuse Bruyère (Médiathèques de la Creuse)

Ce guide explique comment récupérer le dépôt GitHub en local, configurer votre environnement virtuel Python, placer les données et la clé API en sécurité, et collaborer efficacement au quotidien sans conflit Git.

---

## 📑 Sommaire
1. [Cloner le dépôt en local](#1-cloner-le-dépôt-en-local)
2. [Créer et activer l'environnement virtuel (`.venv`)](#2-créer-et-activer-lenvironnement-virtuel-venv)
3. [Placer les données locales et configurer la clé API](#3-placer-les-données-locales-et-configurer-la-clé-api)
4. [Architecture et conventions de chemins](#4-architecture-et-conventions-de-chemins)
5. [Règles d'or de manipulation des données](#5-règles-dor-de-manipulation-des-données)
6. [Workflow Git & Revue de code au quotidien](#6-workflow-git--revue-de-code-au-quotidien)
7. [Lancer l'application Streamlit](#7-lancer-lapplication-streamlit)

---

## 1. Cloner le dépôt en local

Ouvrez un terminal dans le dossier où vous rangez vos projets et exécutez :

```bash
git clone https://github.com/VOTRE_PSEUDO/Lire_en_Creuse.git
cd Lire_en_Creuse
```

*(Remplacez `VOTRE_PSEUDO` par l'identifiant du propriétaire du dépôt GitHub.)*

---

## 2. Créer et activer l'environnement virtuel (`.venv`)

Afin que toute l'équipe exécute le code avec les mêmes versions de bibliothèques (`pandas`, `duckdb`, `scikit-learn`, `streamlit`, `matplotlib`, `seaborn`), créez l'environnement virtuel directement à l'intérieur du dossier `Lire_en_Creuse/` :

### 🐧 Sous Linux / Ubuntu / macOS
```bash
# Si python3-venv n'est pas encore installé sur Ubuntu :
# sudo apt update && sudo apt install -y python3-venv python3-full

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 🪟 Sous Windows (PowerShell ou Git Bash)
```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> [!IMPORTANT]
> **Configuration indispensable dans VS Code :**  
> Lorsque vous ouvrez un notebook (`.ipynb`), cliquez sur le sélecteur de noyau en haut à droite de l'éditeur et choisissez l'interpréteur **`.venv`** (`Lire_en_Creuse/.venv/bin/python`).

---

## 3. Placer les données locales et configurer la clé API

Pour garder le dépôt GitHub léger et protéger nos clés d'accès, les dossiers `Data/`, `donnees_propres/`, `visuels/` ainsi que le fichier `.env` sont volontairement ignorés par `.gitignore`.

### Étape A — Ajouter les données sources
1. Créez un dossier `Data/` à la racine de `Lire_en_Creuse/`.
2. Copiez-y les 5 fichiers CSV bruts de l'extrait Open Library :
   * `livres.csv`
   * `auteurs.csv`
   * `livres_auteurs.csv`
   * `livres_sujets.csv`
   * `notes.csv`
3. Créez également les dossiers vides `donnees_propres/` et `visuels/` à la racine si besoin (les scripts et notebooks les créeront automatiquement).

### Étape B — Configurer la clé Google Books API
```bash
cp .env.example .env
```

Ouvrez le fichier `.env` nouvellement créé et renseignez votre clé personnelle :
```env
GOOGLE_BOOKS_API_KEY=votre_cle_api_google_books
```

> [!WARNING]
> **Règle de sécurité absolue :** Ne jamais écrire une clé API en dur dans un notebook ou un script Python, et ne jamais forcer l'ajout du fichier `.env` dans Git.

---

## 4. Architecture et conventions de chemins

```text
Lire_en_Creuse/
├── .venv/                   # Environnement virtuel local (ignoré par Git)
├── app/                     # Application web Streamlit (app.py)
├── dashboard/               # Tableau de bord Power BI (.pbix) et ressources (ignoré par Git)
├── Data/                    # 5 CSV bruts Open Library (ignoré par Git)
├── Documents/               # Étude de marché et supports de présentation
├── donnees_propres/         # Tables nettoyées et enrichies exportées (ignoré par Git)
├── notebooks/               # Notebooks Jupyter d'exploration et de modélisation
├── visuels/                 # Graphiques exportés en PNG (ignoré par Git)
├── .env                     # Clés API locales (ignoré par Git)
├── .env.example             # Modèle de configuration partagé
├── .gitignore               # Règles d'exclusion Git
├── GUIDE_COLLABORATEURS.md  # Ce guide d'utilisation
├── README.md                # Présentation générale du projet
└── requirements.txt         # Liste des dépendances Python
```

### 📍 Règle sur les chemins relatifs dans `notebooks/`
Tous les notebooks étant rangés dans le sous-dossier `notebooks/`, utilisez systématiquement `../` pour pointer vers les dossiers situés à la racine du projet :

| Action | Chemin relatif à utiliser depuis `notebooks/` |
| :--- | :--- |
| Lecture des CSV bruts | `../Data/livres.csv` |
| Export des données nettoyées | `../donnees_propres/livrefr.csv` |
| Requêtes DuckDB sur fichier | `SELECT * FROM '../donnees_propres/livrefr.csv'` |
| Sauvegarde des graphiques | `../visuels/mon_graphique.png` |

---

## 5. Règles d'or de manipulation des données (Rappel PO)

* **Protection des données brutes :** Ne jamais écraser les colonnes d'origine ; procéder uniquement par ajout de colonnes nettoyées (`_clean`) ou calculées.
* **Typage des ISBN :** Toujours forcer `dtype={"isbn13": "string", "isbn13_fr": "string"}` lors du chargement avec Pandas.
* **Nettoyage des sujets :** Normaliser en minuscules, supprimer les espaces superflus et écarter les préfixes techniques (`nyt:`, `accessible book`, `protected daisy`, `in library`) ainsi que les termes trop génériques (`general`).
* **Ciblage métier :** Prioriser l'analyse et le filtrage sur les ouvrages disponibles en français (`disponible_fr == 1`) et les 3 genres phares du public senior creusois (*Romans*, *Histoire*, *Livres pratiques*).
* **Quota API Google Books :** Limité à ~1 000 requêtes/jour. Cibler uniquement les livres francophones sans résumé et enregistrer immédiatement les réponses dans un fichier CSV local de cache.

---

## 6. Workflow Git & Revue de code au quotidien

### 1️⃣ Avant de commencer à coder
Récupérez toujours la dernière version validée par l'équipe pour éviter les conflits (surtout sur les fichiers `.ipynb`) :
```bash
git pull origin main
```

### 2️⃣ Vérifier ses modifications avant un commit
* **Dans VS Code :** Ouvrez l'onglet **Contrôle de code source** (`Ctrl + Shift + G`) et cliquez sur un fichier modifié pour inspecter les ajouts (en vert) et suppressions (en rouge).
* **Dans le terminal :**
```bash
git status
git diff
```

### 3️⃣ Envoyer son travail sur GitHub
```bash
# 1. Vérifier que .env, .venv/ et Data/ n'apparaissent pas dans la liste
git status

# 2. Ajouter les fichiers modifiés et créer un commit explicite
git add .
git commit -m "Ajout du nettoyage des sujets et des KPI DuckDB"

# 3. Pousser vers le dépôt distant
git push origin main
```

---

## 7. Lancer l'application Streamlit

Depuis la racine `Lire_en_Creuse/` avec votre environnement `.venv` activé :

```bash
streamlit run app/app.py
```

