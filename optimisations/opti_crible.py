from math import isqrt
from algo_crible_core import generer_base_facteurs, phase_de_criblage, construire_matrice, calculer_facteurs_finaux


def construire_matrice_binaire(relations):
    """Construit une matrice sous forme de masques de bits sur F2."""
    matrice_binaire = []
    for _, exp_vector, _ in relations:
        masque = 0
        for j, expo in enumerate(exp_vector):
            if expo % 2:
                masque |= 1 << j
        matrice_binaire.append(masque)
    return matrice_binaire


def trouver_noyau_matrice_optimise(matrice, nb_colonnes):
    """Version optimisée du calcul du noyau sur F2 via des entiers bitmask."""
    lignes = len(matrice)
    if lignes == 0:
        return []

    pivots = {}
    historiques = [1 << i for i in range(lignes)]
    matrice_reduite = list(matrice)

    pivot_ligne = 0
    for col in range(nb_colonnes):
        pivot_trouve = None
        for r in range(pivot_ligne, lignes):
            if (matrice_reduite[r] >> col) & 1:
                pivot_trouve = r
                break

        if pivot_trouve is None:
            continue

        matrice_reduite[pivot_ligne], matrice_reduite[pivot_trouve] = (
            matrice_reduite[pivot_trouve],
            matrice_reduite[pivot_ligne],
        )
        historiques[pivot_ligne], historiques[pivot_trouve] = (
            historiques[pivot_trouve],
            historiques[pivot_ligne],
        )

        pivot_mask = matrice_reduite[pivot_ligne]
        for r in range(lignes):
            if r != pivot_ligne and ((matrice_reduite[r] >> col) & 1):
                matrice_reduite[r] ^= pivot_mask
                historiques[r] ^= historiques[pivot_ligne]

        pivots[col] = pivot_ligne
        pivot_ligne += 1

    dependances = []
    for r in range(pivot_ligne, lignes):
        if matrice_reduite[r] == 0:
            indices = [i for i in range(lignes) if (historiques[r] >> i) & 1]
            if indices:
                dependances.append(indices)
    return dependances


def algo_crible_quadratic_optimise(n, borne_B=1000, taille_intervalle=5000):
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
            matrice = construire_matrice_binaire(relations)
            dependances = trouver_noyau_matrice_optimise(matrice, len(base_friable))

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


__all__ = ['algo_crible_quadratic_optimise', 'construire_matrice_binaire', 'trouver_noyau_matrice_optimise']
