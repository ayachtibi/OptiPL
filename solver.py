

import pulp


def solve_lp(objective_coeffs, constraints, sense="max"):
    """
    Résout un problème de programmation linéaire
    avec PuLP 4.x.
    """

    # 1. Vérifier le nombre de variables
    n = len(objective_coeffs)

    if n == 0:
        raise ValueError("Le problème doit contenir au moins une variable.")

    # 2. Créer le modèle mathématique
    if sense == "max":
        model = pulp.LpProblem(
            "Optimisation_PL",
            pulp.LpMaximize
        )

    elif sense == "min":
        model = pulp.LpProblem(
            "Optimisation_PL",
            pulp.LpMinimize
        )

    else:
        raise ValueError("Le sens doit être 'max' ou 'min'.")

    # 3. Créer les variables de décision
    variables = [
        model.add_variable(
            f"x{i+1}",
            lowBound=0,
            cat="Continuous"
        )
        for i in range(n)
    ]

    # 4. Définir la fonction objectif
    model += pulp.lpSum(
        objective_coeffs[i] * variables[i]
        for i in range(n)
    ), "Fonction_objectif"

    # 5. Ajouter les contraintes
    for j, (coefficients, operator, rhs) in enumerate(constraints):

        if len(coefficients) != n:
            raise ValueError(
                f"La contrainte {j+1} doit contenir {n} coefficients."
            )

        expression = pulp.lpSum(
            coefficients[i] * variables[i]
            for i in range(n)
        )

        if operator == "<=":
            model += expression <= rhs, f"Contrainte_{j+1}"

        elif operator == ">=":
            model += expression >= rhs, f"Contrainte_{j+1}"

        elif operator == "=":
            model += expression == rhs, f"Contrainte_{j+1}"

        else:
            raise ValueError(
                f"Opérateur incorrect dans la contrainte {j+1}."
            )

    # 6. Résoudre le problème
    stats = model.solve()

    # 7. Récupérer le statut
    status = stats.status_str

    # 8. Récupérer les résultats
    if status == "Optimal":

        solution = {
            f"x{i+1}": pulp.value(variables[i])
            for i in range(n)
        }

        objective_value = stats.objective

    else:
        solution = None
        objective_value = None

    # 9. Retourner les résultats
    return {
        "status": status,
        "solution": solution,
        "objective_value": objective_value
    }


# TEST DU SOLVEUR
if __name__ == "__main__":

    objective = [50, 30]

    constraints = [
        ([4, 2], "<=", 40),
        ([2, 3], "<=", 30)
    ]

    result = solve_lp(
        objective,
        constraints,
        sense="max"
    )

    print("Résultat de l'optimisation :")
    print(result)




if __name__ == "__main__":

    objective = [50, 30]

    constraints = [
        ([4, 2], "<=", 40),
        ([2, 3], "<=", 30)
    ]

    result = solve_lp(
        objective,
        constraints,
        sense="max"
    )

    print(result)


