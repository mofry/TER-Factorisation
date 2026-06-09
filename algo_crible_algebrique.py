from math import gcd, isqrt


def sieve_primes(limit):
    sieve = [True] * (limit + 1)
    primes = []
    for i in range(2, limit + 1):
        if sieve[i]:
            primes.append(i)
            for j in range(i * i, limit + 1, i):
                sieve[j] = False
    return primes


def tonelli_shanks(n, p):
    n %= p
    if n == 0:
        return 0
    if pow(n, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q = p - 1
    s = 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    c = pow(z, q, p)
    r = pow(n, (q + 1) // 2, p)
    t = pow(n, q, p)
    m = s
    while t != 1:
        t2 = t
        i = 0
        while t2 != 1:
            t2 = pow(t2, 2, p)
            i += 1
            if i == m:
                return None
        b = pow(c, 1 << (m - i - 1), p)
        r = (r * b) % p
        c = pow(b, 2, p)
        t = (t * c) % p
        m = i
    return r


def racines_modulo(n, p):
    if p == 2:
        return [1]
    root = tonelli_shanks(n, p)
    if root is None:
        return []
    other = p - root
    return [root] if root == other else [root, other]


def generer_base_facteurs(n, borne_B):
    primes = sieve_primes(borne_B)
    base_friable = []
    for p in primes:
        if p == 2 or pow(n % p, (p - 1) // 2, p) == 1:
            base_friable.append(p)
    return base_friable


def phase_de_criblage(n, base_friable, taille_intervalle):
    depart = isqrt(n) + 1
    X = [depart + i for i in range(taille_intervalle)]
    Y = [x * x - n for x in X]
    exp_vectors = [[0] * len(base_friable) for _ in range(taille_intervalle)]

    for j, p in enumerate(base_friable):
        racines = racines_modulo(n, p)
        if not racines:
            continue
        for r in racines:
            start = (r - depart) % p
            for i in range(start, taille_intervalle, p):
                while Y[i] % p == 0:
                    Y[i] //= p
                    exp_vectors[i][j] += 1

    relations = []
    for i, y in enumerate(Y):
        if abs(y) == 1:
            relations.append((X[i], exp_vectors[i]))
    return relations


def construire_matrice(relations, base_friable, n):
    matrice_binaire = []
    for _, exp_vector in relations:
        matrice_binaire.append([expo % 2 for expo in exp_vector])
    return matrice_binaire


def trouver_noyau_matrice(matrice):
    lignes = len(matrice)
    colonnes = len(matrice[0])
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


def calculer_facteurs_finaux(dependances, relations, base_friable, n):
    for dependance in dependances:
        X = 1
        expo_total = [0] * len(base_friable)
        for index in dependance:
            x_val, exp_vector = relations[index]
            X = (X * x_val) % n
            for j, e in enumerate(exp_vector):
                expo_total[j] += e

        Y = 1
        for p, total in zip(base_friable, expo_total):
            if total:
                Y = (Y * pow(p, total // 2, n)) % n

        facteur1 = gcd(X - Y, n)
        facteur2 = gcd(X + Y, n)
        if 1 < facteur1 < n:
            return facteur1, n // facteur1
        if 1 < facteur2 < n:
            return facteur2, n // facteur2
    return None


def algo_crible_quadratic(n, borne_B=1000, taille_intervalle=5000):
    if n % 2 == 0:
        return 2, n // 2
    if n <= 1:
        return None

    base_friable = generer_base_facteurs(n, borne_B)
    relations = []
    interval = taille_intervalle

    while len(relations) < len(base_friable) + 2:
        nouvelles_relations = phase_de_criblage(n, base_friable, interval)
        for relation in nouvelles_relations:
            if relation not in relations:
                relations.append(relation)

        if len(relations) >= len(base_friable) + 2:
            matrice = construire_matrice(relations, base_friable, n)
            dependances = trouver_noyau_matrice(matrice)
            if dependances:
                facteurs = calculer_facteurs_finaux(dependances, relations, base_friable, n)
                if facteurs:
                    return facteurs

        interval += taille_intervalle
        if interval > taille_intervalle * 6:
            borne_B *= 2
            base_friable = generer_base_facteurs(n, borne_B)
            relations = []
            interval = taille_intervalle

    return None
