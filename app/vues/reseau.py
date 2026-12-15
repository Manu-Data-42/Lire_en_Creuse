# Page « Le Réseau Lire en Creuse Bruyere » · responsable : Florian
import streamlit as st


def afficher():
    #st.title("Le Réseau Lire en Creuse Bruyere")
    #st.info("Page en construction.")
    st.title("Bienvenue au Réseau Lire en Creuse")

    st.header("Notre histoire")

    st.write("Tout a commencé en 1998, dans le petit local d'une mairie. " \
    "" \
    "Huguette, bibliothécaire bénévole, prêtait une centaine de livres le mercredi après-midi, entre deux cafés. " \
    "Les habitants de trois communes voisines ont commencé à venir, puis à se passer le mot. " \
    )
    st.image("app/assets/huguette.webp", caption="Huguette, à l'origine du Projet, 1999")

    st.write("Au fil des années, d'autres communes se sont jointes à elle. Aujourd'hui, cinq médiathèques forment le reseau Lire en Creuse, et plus de 5000 livres circulent de l'une à l'autre" \
    "")

    colonne1, colonne2, colonne3 = st.columns(3)
    colonne1.metric("Depuis", "1998")
    colonne2.metric("Médiathèques", 5)
    colonne3.metric("Livres au catalogue", "5 292")
    st.image("app/assets/theplacetobe.webp", caption="Notre réseau est un lieu de vie pour la population Creusoise")

    st.write("Notre territoire est rural. Les distances sont longues, et les habitants ne sont pas toujours très mobiles. Beaucoup de nos lecteurs sont des seniors." \
    "Pour eux, la médiathèque est autant un lieu de lecture qu'un endroit où l'on se retrouve" \
    "")
    st.info("Depuis que je suis seule, c'est ici que je retrouve du monde "
            "et Huguette me garde toujours le dernier polar ! \n\n"
            "- Marguerite, 78 ans, lectrice depuis 1999"
            )
    st.write("Mais depuis quelques années, nos rayons se vident. La fréquentation baisse. Les habitués vieillissent, " \
    "les plus jeunes ne viennent plus, et on nous dit souvent: 'Je ne sais plus quoi lire'. ")
    st.write("Alors nous avons une idée: Et si nous aidions chacun à trouver sa prochaine lecture, à partir d'un livre qu'il a aimé ?")

    st.header("Voici nos cinq médiathèques")

    mediathèques = [
        {"nom": "La petite Bibliothèque", "commune": "Saint-Pardoux-le-Bois", "depuis": 1998,
        "texte": "Le local historique, celui d'Huguette", "image": "La petite Bibliothèque.jpeg"},
        {"nom": "Le Moulin des Livres", "commune": "Chambon-sur-Creuse", "depuis": 2004, "texte": "Un ancien moulin, avec un coin tisane.", "image": "Le Moulin des Livres.webp"},
        {"nom": "La Maison de la Lecture", "commune": "Ladapeyre", "depuis": 2009, "texte": "La plus grande, avec un rayon de grands caractères.", "image": "La Maison de la Lecture.webp"},
        {"nom": "Le Relais des Lecteurs", "commune": "Bonnat-les-Pins", "depuis": 2015, "texte": "Prête des livres à domicile.", "image": "Le Relais des Lecteurs.webp"},
        {"nom": "L'Escale", "commune": "Nouzerines", "depuis": 2021, "texte": "Ateliers numériques pour seniors.", "image": "L'escale.webp"}
    ]

    colonnes = st.columns(5)

    for i in range(5):
        with colonnes[i]:
            st.image("app/assets/" + mediathèques[i]["image"])
            st.markdown(f"**{mediathèques[i]['nom']}**")
            st.caption(f"{mediathèques[i]['commune']}, depuis {mediathèques[i]['depuis']}")
            st.write(mediathèques[i]["texte"])

        
