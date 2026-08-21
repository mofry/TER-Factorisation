from math import isqrt
from algo_crible_core import generer_base_facteurs, phase_de_criblage, construire_matrice, calculer_facteurs_finaux


def trouver_noyau_matrice(matrice):
    lignes = len(matrice)
    colonnes = len(matrice[0]) if lignes else 0
    historique = [[1 if i == j else 0 for j in range(lignes)] for i in range(lignes)]
    pivot_ligne = 0

    for c in range(colonnes):
        pivot_trouve = -1
        for r in range(pivot_ligne, lignes):
            if matrice[r][c] == 1:
                pivot_trouve = r
                break
        if pivot_trouve == -1:
            continue
        matrice[pivot_ligne], matrice[pivot_trouve] = matrice[pivot_trouve], matrice[pivot_ligne]
        historique[pivot_ligne], historique[pivot_trouve] = historique[pivot_trouve], historique[pivot_ligne]

        for r in range(lignes):
            if r != pivot_ligne and matrice[r][c] == 1:
                matrice[r] = [(a ^ b) for a, b in zip(matrice[r], matrice[pivot_ligne])]
                historique[r] = [(a ^ b) for a, b in zip(historique[r], historique[pivot_ligne])]
        pivot_ligne += 1

    dependances = []
    for r in range(pivot_ligne, lignes):
        if all(value == 0 for value in matrice[r]):
            indices = [i for i, val in enumerate(historique[r]) if val == 1]
            if indices:
                dependances.append(indices)
    return dependances


def algo_crible_quadratic(n, borne_B=1000, taille_intervalle=5000):
    if n % 2 == 0:
        return 2, n // 2
    if n <= 1:
        return None

    base_friable = generer_base_facteurs(n, borne_B)
    relations = []
    depart_initial = isqrt(n) + 1
    bloc = 0
    cible_relations = len(base_friable) + 10

    while True:
        depart = depart_initial + bloc * taille_intervalle
        nouvelles_relations = phase_de_criblage(n, base_friable, depart, taille_intervalle)
        relations.extend(nouvelles_relations)

        if len(relations) >= cible_relations:
            matrice_entiere = construire_matrice(relations)
            matrice_mod2 = [[expo % 2 for expo in ligne] for ligne in matrice_entiere]
            dependances = trouver_noyau_matrice(matrice_mod2)

            if dependances:
                facteurs = calculer_facteurs_finaux(dependances, relations, base_friable, n)
                if facteurs:
                    return facteurs

        bloc += 1

        if bloc > 10:
            borne_B *= 2
            base_friable = generer_base_facteurs(n, borne_B)
            relations = []
            bloc = 0
            cible_relations = len(base_friable) + 10

        if bloc * taille_intervalle > taille_intervalle * 50:
            # On étend la recherche si le crible n'a pas encore donné assez de relations.
            taille_intervalle *= 2

    return None


__all__ = ['algo_crible_quadratic', 'trouver_noyau_matrice']
