from math import isqrt
from math import gcd


def sieve_primes(limit):
    """Génère la liste des facteurs premiers jusqu'à `limit`."""
    sieve = [True] * (limit + 1)
    primes = []
    for i in range(2, limit + 1):
        if sieve[i]:
            primes.append(i)
            for j in range(i * i, limit + 1, i):
                sieve[j] = False
    return primes


def tonelli_shanks(n, p):
    """Racine carrée de n modulo p, retourne None si pas de racine."""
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


def phase_de_criblage(n, base_friable, depart, taille_intervalle):
    X = [depart + i for i in range(taille_intervalle)]
    Y = [x * x - n for x in X]
    exp_vectors = [[0] * len(base_friable) for _ in range(taille_intervalle)]

    # On travaille sur la valeur absolue de Y pour garder le signe séparé.
    Y_sign = [1 if y >= 0 else -1 for y in Y]
    Y = [abs(y) for y in Y]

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
        if y == 1:
            relations.append((X[i], exp_vectors[i], Y_sign[i]))
    return relations


def construire_matrice(relations):
    """Retourne la matrice entière des exposants (liste de listes int)."""
    matrice = []
    for _, exp_vector, _ in relations:
        matrice.append(list(exp_vector))
    return matrice


def calculer_facteurs_finaux(dependances, relations, base_friable, n):
    for dependance in dependances:
        X = 1
        expo_total = [0] * len(base_friable)
        for index in dependance:
            x_val, exp_vector, _ = relations[index]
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


__all__ = [
    'sieve_primes', 'tonelli_shanks', 'racines_modulo', 'generer_base_facteurs',
    'phase_de_criblage', 'construire_matrice', 'calculer_facteurs_finaux'
]
