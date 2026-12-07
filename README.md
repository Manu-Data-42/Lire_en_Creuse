# 📚 Data Pulse — Système de Recommandation de Livres (Réseau Lire Creuse Bruyère)

> *« Transformer les données en idées, et les idées en impact. »*

## 🎯 Contexte et Objectif du Projet
Ce dépôt héberge les travaux du cabinet **Data Pulse** dans le cadre d'une mission de 7 semaines pour le **Réseau Lire Creuse Bruyère**, un réseau de médiathèques d'une communauté de communes rurale de la Creuse.

Face à une baisse de fréquentation physique (et un territoire rural vieillissant où plus de 90 % des habitants ne sont pas inscrits), l'objectif est de concevoir un **service numérique complémentaire au prêt classique** :
1. **Étude de marché territoriale :** Croisement des données démographiques (Insee), d'équipements (data.gouv.fr / Observatoire de la lecture publique) et des habitudes de lecture (Baromètre CNL 2025) pour orienter la stratégie produit vers le public senior et l'offre francophone.
2. **Nettoyage & Enrichissement du catalogue :** Exploration et filtrage d'un extrait Open Library (49 067 œuvres), priorisation des ouvrages disponibles en français (`disponible_fr == 1`) et enrichissement des résumés manquants via les APIs Google Books et BnF SRU.
3. **Moteur de recommandation (*Cold Start*) :** Algorithme de filtrage basé sur le contenu (`scikit-learn`, TF-IDF / plus proches voisins) recommandant 5 livres proches à partir d'un ouvrage apprécié, sans historique utilisateur préalable.
4. **Restitution & Pilotage :** Application interactive **Streamlit** (avec affichage des couvertures via l'API Open Library Covers) et tableau de bord des KPI du catalogue sous **Power BI**.

---

## 🗂️ Architecture du Dépôt

```text
Lire_en_Creuse/
├── app/                 # Code source de l'application web Streamlit
├── dashboard/           # Ressources et maquettes du tableau de bord Power BI
├── Documents/           # Livrables d'étude de marché et supports de présentation
├── notebooks/           # Notebooks Jupyter d'exploration, de nettoyage et de modélisation
├── .env.example         # Modèle des variables d'environnement (clés API)
├── .gitignore           # Exclusion des données brutes, secrets (.env) et de .venv/
├── requirements.txt     # Dépendances Python du projet
└── README.md            # Documentation principale du dépôt
