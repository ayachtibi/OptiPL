
import streamlit as st
from solver import solve_lp
from graphique import solve_graphical

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="OptiPL",
    page_icon="📊",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #F4F6FA;
}
h1, h2, h3 {
    color: #172B4D;
}
.card {
    background-color: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #E5EAF2;
    margin-bottom: 15px;
}
.stButton button {
    background-color: #244B80;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 25px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- EN-TETE ----------------

st.title("📊 OptiPL")
st.caption("Votre outil de résolution en programmation linéaire")

st.divider()

st.markdown("""
### Bienvenue sur OptiPL !

Modélisez votre problème d'optimisation et obtenez
sa solution grâce à deux méthodes complémentaires.
""")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="card">
        <h3>📈 Méthode graphique</h3>
        <p>Visualisez les contraintes, la région réalisable
        et le point optimal de votre problème.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="card">
        <h3>⚙️ Méthode exacte avec PuLP</h3>
        <p>Résolvez automatiquement votre programme
        linéaire et obtenez les valeurs optimales.</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ---------------- DEFINITION DU PROBLEME ----------------

st.header("1. Définition du problème")

sens = st.radio(
    "Sens de l'optimisation",
    ["Maximisation", "Minimisation"],
    horizontal=True
)

n = st.selectbox(
    "Nombre de variables",
    [2, 3],
    index=0
)

# Choix de la méthode

if n == 2:
    methode = st.radio(
        "Méthode de résolution",
        ["Méthode graphique", "Méthode exacte avec PuLP"],
        horizontal=True
    )
else:
    methode = "Méthode exacte avec PuLP"
    st.info("La méthode graphique est disponible uniquement pour deux variables.")

# ---------------- FONCTION OBJECTIF ----------------

st.subheader("Fonction objectif")
st.write("Saisissez les coefficients de votre fonction objectif.")

cols = st.columns(n)
objectif = []

for i in range(n):
    with cols[i]:
        valeur = st.number_input(
            f"Coefficient de x{i+1}",
            value=0.0,
            key=f"obj_{i}"
        )
        objectif.append(valeur)

# ---------------- CONTRAINTES ----------------

st.subheader("Contraintes")

nb_contraintes = st.number_input(
    "Nombre de contraintes",
    min_value=1,
    max_value=10,
    value=2,
    step=1
)

contraintes = []

for j in range(int(nb_contraintes)):

    st.write(f"**Contrainte {j+1}**")

    cols = st.columns(n + 2)
    coefficients = []

    for i in range(n):
        with cols[i]:
            c = st.number_input(
                f"Coefficient de x{i+1}",
                value=0.0,
                key=f"c_{j}_{i}"
            )
            coefficients.append(c)

    with cols[n]:
        operateur = st.selectbox(
            "Opérateur",
            ["<=", ">=", "="],
            key=f"op_{j}"
        )

    with cols[n+1]:
        rhs = st.number_input(
            "Second membre",
            value=0.0,
            key=f"rhs_{j}"
        )

    contraintes.append((coefficients, operateur, rhs))

st.write("Conditions de non-négativité : toutes les variables ≥ 0.")

# ---------------- RECAPITULATIF ----------------

st.divider()
st.header("2. Récapitulatif du problème")

symbole = "Max" if sens == "Maximisation" else "Min"

expression = " + ".join(
    f"{objectif[i]:g}x{i+1}" for i in range(n)
)

st.markdown(f"**{symbole} Z = {expression}**")

st.write("Sous les contraintes :")

for j, (coeffs, op, rhs) in enumerate(contraintes):
    expression = " + ".join(
        f"{coeffs[i]:g}x{i+1}" for i in range(n)
    )
    st.write(f"{j+1}. {expression} {op} {rhs:g}")

# ---------------- RESOLUTION ----------------

st.divider()
st.header("3. Résolution")

if st.button("🚀 Résoudre le problème", use_container_width=True):

    sens_pulp = "max" if sens == "Maximisation" else "min"

    try:
        if methode == "Méthode graphique":

            resultat = solve_graphical(
                objectif,
                contraintes,
                sense=sens_pulp
            )

            st.subheader("Résultat de la méthode graphique")

            if resultat.get("solution") is not None:
                st.success("Une solution optimale a été trouvée !")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Valeur optimale de Z",
                        f"{resultat['objective_value']:.4g}"
                    )

                with col2:
                    for variable, valeur in resultat["solution"].items():
                        st.metric(variable, f"{valeur:.4g}")

                st.subheader("Représentation graphique")
                st.pyplot(resultat["figure"])

            else:
                st.warning("Aucune solution optimale n'a été trouvée.")

        else:

            resultat = solve_lp(
                objectif,
                contraintes,
                sense=sens_pulp
            )

            st.subheader("Résultat de la méthode exacte avec PuLP")

            if resultat["status"] == "Optimal":

                st.success("Solution optimale trouvée !")

                st.metric(
                    "Valeur optimale de Z",
                    f"{resultat['objective_value']:.4g}"
                )

                st.subheader("Valeurs des variables")

                cols = st.columns(n)

                for i, (variable, valeur) in enumerate(
                    resultat["solution"].items()
                ):
                    with cols[i]:
                        st.metric(variable, f"{valeur:.4g}")

            else:
                st.warning(
                    f"Le solveur n'a pas trouvé de solution optimale. "
                    f"Statut : {resultat['status']}"
                )

    except Exception as erreur:
        st.error(f"Une erreur est survenue : {erreur}")

# ---------------- PIED DE PAGE ----------------

st.divider()

st.caption("OptiPL | Projet de programmation linéaire")
