import numpy as np
import matplotlib.pyplot as plt
from itertools import combinations


def solve_graphical(objective_coeffs, constraints, sense="max"):

    # 1. Vérifier que le problème contient exactement 2 variables
    if len(objective_coeffs) != 2:
        raise ValueError(
            "La méthode graphique nécessite exactement 2 variables."
        )

    # 2. Définir les droites frontières
    # Chaque droite est représentée par a*x + b*y = c

    lines = [(1, 0, 0), (0, 1, 0)]

    for coefficients, operator, rhs in constraints:
        if len(coefficients) != 2:
            raise ValueError("Chaque contrainte doit avoir 2 coefficients.")

        lines.append((coefficients[0], coefficients[1], rhs))

    # 3. Calculer les intersections entre les droites

    candidates = []

    for line1, line2 in combinations(lines, 2):

        a1, b1, c1 = line1
        a2, b2, c2 = line2

        matrix = np.array([
            [a1, b1],
            [a2, b2]
        ], dtype=float)

        rhs_vector = np.array([c1, c2], dtype=float)

        # Vérifier si les droites ont une intersection unique
        if abs(np.linalg.det(matrix)) < 1e-10:
            continue

        x, y = np.linalg.solve(matrix, rhs_vector)

        candidates.append((x, y))

    # 4. Garder uniquement les points réalisables

    feasible_points = []
    tolerance = 1e-7

    for x, y in candidates:

        if x < -tolerance or y < -tolerance:
            continue

        feasible = True

        for coefficients, operator, rhs in constraints:

            value = coefficients[0] * x + coefficients[1] * y

            if operator == "<=" and value > rhs + tolerance:
                feasible = False

            elif operator == ">=" and value < rhs - tolerance:
                feasible = False

            elif operator == "=" and abs(value - rhs) > tolerance:
                feasible = False

        if feasible:
            point = (max(0, x), max(0, y))

            if not any(
                np.allclose(point, p, atol=tolerance)
                for p in feasible_points
            ):
                feasible_points.append(point)

    # 5. Vérifier l'existence de points réalisables

    if not feasible_points:
        return {
            "status": "Infeasible",
            "solution": None,
            "objective_value": None,
            "vertices": [],
            "figure": None
        }

    # 6. Calculer la fonction objectif à chaque sommet

    def objective_value(point):
        return (
            objective_coeffs[0] * point[0]
            + objective_coeffs[1] * point[1]
        )

    if sense == "max":
        optimal_point = max(feasible_points, key=objective_value)

    elif sense == "min":
        optimal_point = min(feasible_points, key=objective_value)

    else:
        raise ValueError("Le sens doit être 'max' ou 'min'.")

    best_value = objective_value(optimal_point)

    # 7. Préparer le graphique

    max_x = max([p[0] for p in feasible_points] + [5]) + 2
    max_y = max([p[1] for p in feasible_points] + [5]) + 2

    fig, ax = plt.subplots(figsize=(9, 6))

    x_values = np.linspace(0, max_x, 300)

    # Tracer les droites des contraintes
    for i, (coefficients, operator, rhs) in enumerate(constraints):

        a, b = coefficients

        if abs(b) > 1e-10:
            y_values = (rhs - a * x_values) / b
            ax.plot(x_values, y_values, label=f"Contrainte {i+1}")

        elif abs(a) > 1e-10:
            ax.axvline(rhs / a, label=f"Contrainte {i+1}")

    # 8. Représenter la région réalisable
    ordered_points = sorted(
        feasible_points,
        key=lambda p: np.arctan2(
            p[1] - np.mean([v[1] for v in feasible_points]),
            p[0] - np.mean([v[0] for v in feasible_points])
        )
    )

    if len(ordered_points) >= 3:
        polygon = np.array(ordered_points)
        ax.fill(
            polygon[:, 0],
            polygon[:, 1],
            alpha=0.25,
            label="Région réalisable"
        )

    # Afficher les sommets
    for x, y in feasible_points:
        ax.scatter(x, y, color="blue")
        ax.annotate(
            f"({x:.2f}, {y:.2f})",
            (x, y),
            xytext=(5, 7),
            textcoords="offset points"
        )

    # Afficher le point optimal
    ax.scatter(
        optimal_point[0],
        optimal_point[1],
        color="red",
        s=100,
        label="Solution optimale",
        zorder=5
    )

    ax.set_xlim(0, max_x)
    ax.set_ylim(0, max_y)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("Résolution graphique du programme linéaire")
    ax.grid(True)
    ax.legend()

    fig.tight_layout()

    # 9. Retourner les résultats

    return {
        "status": "Optimal",
        "solution": {
            "x1": optimal_point[0],
            "x2": optimal_point[1]
        },
        "objective_value": best_value,
        "vertices": feasible_points,
        "figure": fig
    }



# TEST DE LA METHODE GRAPHIQUE
if __name__ == "__main__":

    # Fonction objectif : Max Z = 50x1 + 30x2
    objective = [50, 30]

    # Contraintes du problème
    constraints = [
        ([4, 2], "<=", 40),
        ([2, 3], "<=", 30)
    ]

    # Résolution graphique
    result = solve_graphical(
        objective,
        constraints,
        sense="max"
    )

    # Affichage des résultats
    print("Résultat de la méthode graphique :")
    print("Statut :", result["status"])
    print("Solution :", result["solution"])
    print("Valeur optimale :", result["objective_value"])
    print("Sommets :", result["vertices"])

    # Afficher le graphique
    if result["figure"] is not None:
        plt.show()
