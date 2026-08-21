from math import gcd


def est_premier(n):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def f(x, n):
    return (x**2 + 1) % n


def algo_rho_pollard_facteur(n, x0=2, c=1):
    """
    Trouve UN facteur non-trivial de n en utilisant l'algo de Pollard rho.
    Retourne None si échec (collision totale).
    """
    if n % 2 == 0:
        return 2
    
    x, y, pgcd = x0, x0, 1
    
    while pgcd == 1:
        x = (x**2 + c) % n
        y = (y**2 + c) % n
        y = (y**2 + c) % n
        pgcd = gcd(abs(x - y), n)
        
        if pgcd == n:
            return None  # Échec, collision totale
    
    if pgcd != n and pgcd != 1:
        return pgcd
    return None


def algo_rho_pollard(n):
    """
    Factorise complètement n en nombres premiers en utilisant Pollard rho récursivement.
    """
    if n == 1:
        return []
    
    if est_premier(n):
        return [n]
    
    # Essayer plusieurs paramètres x0 en cas d'échec
    for x0 in range(2, 10):
        facteur = algo_rho_pollard_facteur(n, x0=x0, c=1)
        if facteur is not None:
            # Factoriser récursivement le facteur et n/facteur
            q = n // facteur
            return sorted(algo_rho_pollard(facteur) + algo_rho_pollard(q))
    
    # Si tous les x0 échouent, retourner n comme premier (ou utiliser naif fallback)
    return [n]

            
