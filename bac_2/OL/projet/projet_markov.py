from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import loadmat
from scipy.optimize import linprog

fichier = Path(__file__).parent / "data_small_roads.mat"
donnees = loadmat(fichier)

G = donnees["G"].toarray()
mu = donnees["mu"].ravel()
noms = [str(np.ravel(nom)[0]) for nom in donnees["city_names"].ravel()]
n = G.shape[0]
degres = np.count_nonzero(G, axis=1)
tolerance = 1e-9  # en dessous de ce seuil, une valeur est consideree comme nulle


def resoudre(epsilon):
    n = G.shape[0]
    mu_cible = (1 - epsilon) * mu + epsilon * np.ones(n) / n

    omega = []
    for i in range(n):
        for j in range(n):
            if G[i, j] > 0 or i == j:
                omega.append((i, j))

    m = len(omega)
    # Variables : T, delta_plus, delta_moins, A, B, C (A, B, C : variables d'ecart).
    c = [1] * m + [0] * (5 * m)
    A_eq = []
    b_eq = []

    # G[i, j] + delta_plus[i, j] - delta_moins[i, j] - A[i, j] = 0
    for k in range(m):
        i, j = omega[k]
        ligne = [0] * (6 * m)
        ligne[m + k] = 1
        ligne[2 * m + k] = -1
        ligne[3 * m + k] = -1
        A_eq.append(ligne)
        b_eq.append(-G[i, j])

    # Pour chaque ligne i : somme_j(delta_plus[i, j] - delta_moins[i, j]) = 0
    for i in range(n):
        ligne = [0] * (6 * m)
        for k in range(m):
            ligne_i, colonne_j = omega[k]
            if ligne_i == i:
                ligne[m + k] = 1
                ligne[2 * m + k] = -1
        A_eq.append(ligne)
        b_eq.append(0)

    # mu_cible.T @ (G + delta_plus - delta_moins) = mu_cible.T
    for j in range(n):
        ligne = [0] * (6 * m)
        for k in range(m):
            ligne_i, colonne_j = omega[k]
            if colonne_j == j:
                ligne[m + k] = mu_cible[ligne_i]
                ligne[2 * m + k] = -mu_cible[ligne_i]
        A_eq.append(ligne)
        b_eq.append(mu_cible[j] - mu_cible @ G[:, j])

    # T[i, j] - delta_plus[i, j] + delta_moins[i, j] - B[i, j] = 0
    for k in range(m):
        ligne = [0] * (6 * m)
        ligne[k] = 1
        ligne[m + k] = -1
        ligne[2 * m + k] = 1
        ligne[4 * m + k] = -1
        A_eq.append(ligne)
        b_eq.append(0)

    # T[i, j] + delta_plus[i, j] - delta_moins[i, j] - C[i, j] = 0
    for k in range(m):
        ligne = [0] * (6 * m)
        ligne[k] = 1
        ligne[m + k] = 1
        ligne[2 * m + k] = -1
        ligne[5 * m + k] = -1
        A_eq.append(ligne)
        b_eq.append(0)

    # Hors de omega, delta_plus et delta_moins sont nuls par construction.
    matrice_contraintes = np.asarray(A_eq, dtype=float)

    resultat = linprog(
        c, A_eq=matrice_contraintes, b_eq=b_eq,
        bounds=(0, None), method="highs"
    )
    if not resultat.success:
        raise RuntimeError(f"Echec pour epsilon = {epsilon} : {resultat.message}")
    return resultat, omega, mu_cible, matrice_contraintes


# Donnees
print(f"n = {n} villes, {np.count_nonzero(G)} transitions non nulles, "
      f"{np.count_nonzero(np.diag(G))} boucles")
print(f"Villes sous la moyenne : {np.count_nonzero(mu < 1 / n)}")

# Questions 3 et 4 : resolution et verification pour epsilon = 0,1
epsilon = 0.1
resultat, omega, mu_cible, matrice_contraintes = resoudre(epsilon)
m = len(omega)
print(f"\n|Omega| = {m}, variables = {6 * m}, contraintes = {matrice_contraintes.shape[0]}")
print(f"Valeur optimale : {resultat.fun:.4f}")

# Calcul de delta a partir de la solution optimale
delta = np.zeros((n, n))
for k in range(m):
    i, j = omega[k]
    delta[i, j] = resultat.x[m + k] - resultat.x[2 * m + k]
G_chapeau = G + delta

erreur_lignes = np.max(np.abs(G_chapeau.sum(axis=1) - 1))
erreur_stationnarite = np.max(np.abs(mu_cible @ G_chapeau - mu_cible))
print(f"min G_chapeau : {G_chapeau.min():.3g}")
print(f"Erreur sur les sommes de lignes : {erreur_lignes:.3g}")
print(f"Erreur de stationnarite : {erreur_stationnarite:.3g}")
if G_chapeau.min() < -tolerance or max(erreur_lignes, erreur_stationnarite) > tolerance:
    raise ValueError("G_chapeau ne verifie pas les conditions demandees.")

# Question 5 : transitions les plus modifiees
transitions_modifiees = [(i, j) for i, j in omega if abs(delta[i, j]) > tolerance]
transitions_modifiees.sort(key=lambda position: abs(delta[position]), reverse=True)
print("\nTransitions les plus modifiees (villes numerotees de 1 a n) :")
for i, j in transitions_modifiees[:5]:
    print(f"  {noms[i]} ({i + 1}, {degres[i]} routes) -> {noms[j]} ({j + 1}, {degres[j]} routes) : "
          f"G = {G[i, j]:.4f}, Delta = {delta[i, j]:+.4f}, G_chapeau = {G_chapeau[i, j]:.4f}")

# Question 6 : parcimonie
nombre_modifiees = len(transitions_modifiees)
boucles = 0
for i, j in transitions_modifiees:
    if i == j:
        boucles += 1
lignes_modifiees = len({i for i, j in transitions_modifiees})
print(f"\nTransitions modifiees : {nombre_modifiees} / {m} = {100 * nombre_modifiees / m:.2f} %")
print(f"  dont {nombre_modifiees - boucles} transitions existantes et {boucles} boucles ajoutees")
print(f"  {lignes_modifiees} lignes modifiees sur {n}")

# Question 7 : on garde les colonnes correspondant aux variables positives.
indices_positifs = np.flatnonzero(resultat.x > tolerance)
nombre_positives = len(indices_positifs)
rang = np.linalg.matrix_rank(matrice_contraintes[:, indices_positifs])
print(f"\nVariables positives : {nombre_positives}")
print(f"Rang des colonnes correspondantes : {rang}")
if rang == nombre_positives:
    print("La solution est un sommet, a la precision numerique pres.")
else:
    print("Le critere numerique de sommet n'est pas verifie.")

# Figure 1 : distributions initiale et cible, villes triees par mu decroissant
ordre = np.argsort(-mu, kind="stable")
rangs = np.arange(1, n + 1)
plt.figure(figsize=(8, 3.4))
plt.plot(rangs, mu[ordre], drawstyle="steps-mid", label=r"$\mu$ (initiale)")
plt.plot(rangs, mu_cible[ordre], drawstyle="steps-mid",
         label=r"$\widehat{\mu}$ (cible, $\varepsilon = 0{,}1$)")
plt.axhline(1 / n, color="gray", linestyle="--", linewidth=1, label="moyenne")
plt.xlabel(r"Villes triées par $\mu_i$ décroissant")
plt.ylabel("Probabilité stationnaire")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(fichier.parent / "comparaison_distributions.png", dpi=150)

# Question 8 : sensibilite a la cible
epsilons = [0.05, 0.1, 0.25, 0.5, 0.75]
couts = []
nombres_modifies = []
print()
for epsilon_test in epsilons:
    resultat_test = resoudre(epsilon_test)[0]
    modifications = resultat_test.x[m:2 * m] - resultat_test.x[2 * m:3 * m]
    nombre = np.count_nonzero(np.abs(modifications) > tolerance)
    couts.append(resultat_test.fun)
    nombres_modifies.append(nombre)
    print(f"Epsilon : {epsilon_test} | Cout : {resultat_test.fun:.4f} | "
          f"Cout / epsilon : {resultat_test.fun / epsilon_test:.1f} | "
          f"Transitions modifiees : {nombre} ({100 * nombre / m:.1f} %)")

# Figure 2 : cout optimal et nombre de transitions modifiees selon epsilon
plt.figure(figsize=(9, 3.2))

plt.subplot(1, 2, 1)
plt.plot(epsilons, couts, "o-")
plt.xlabel(r"$\varepsilon$")
plt.ylabel(r"$\|\Delta^*\|_1$")
plt.grid(True)

plt.subplot(1, 2, 2)
plt.plot(epsilons, nombres_modifies, "o-")
plt.xlabel(r"$\varepsilon$")
plt.ylabel("Transitions modifiées")
plt.grid(True)

plt.tight_layout()
plt.savefig(fichier.parent / "sensibilite_rapport.png", dpi=150)
