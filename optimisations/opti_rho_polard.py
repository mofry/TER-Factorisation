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


from math import gcd

def algo_rho_pollard_facteur(n, x0=2, c=1, M=100):
    """
    Trouve UN facteur non-trivial de n en utilisant l'algo de Pollard rho.
    Intègre l'accumulation par bloc ET le rembobinage en cas de collision totale.
    """
    if n % 2 == 0:
        return 2
    
    x, y, pgcd = x0, x0, 1
    
    while pgcd == 1:
        # 1. Sauvegarde de l'état avant d'entamer le bloc
        x_sauvegarde = x
        y_sauvegarde = y
        P = 1
        
        # 2. Exécution du bloc de taille M (Accumulation)
        for _ in range(M):
            x = (x**2 + c) % n
            y = (y**2 + c) % n
            y = (y**2 + c) % n
            P = (P * abs(x - y)) % n
            
        # 3. Calcul du PGCD unique pour tout le bloc
        pgcd = gcd(P, n)
        
        # 4. GESTION DE LA COLLISION (Le rembobinage)
        if pgcd == n:
            # On restaure l'état d'avant le bloc
            x, y = x_sauvegarde, y_sauvegarde
            
            # On refait les calculs pas à pas pour intercepter le facteur
            for _ in range(M):
                x = (x**2 + c) % n
                y = (y**2 + c) % n
                y = (y**2 + c) % n
                pgcd = gcd(abs(x - y), n)
                
                # Dès qu'un facteur valide est trouvé, on stoppe tout
                if pgcd > 1:
                    break
            
            # Si même pas à pas le pgcd vaut n, c'est un vrai échec
            if pgcd == n:
                return None
            else:
                return pgcd # On a sauvé la situation !

    # Si on sort du while (pgcd > 1 et pgcd != n)
    return pgcd

def opti_rho_pollard(n,M):
    """
    Factorise complètement n en nombres premiers en utilisant Pollard rho récursivement.
    """
    if n == 1:
        return []
    
    if est_premier(n):
        return [n]
    
    # Essayer plusieurs paramètres x0 en cas d'échec
    for x0 in range(2, 10):
        facteur = algo_rho_pollard_facteur(n, x0=x0, c=1, M=M)
        if facteur is not None:
            # Factoriser récursivement le facteur et n/facteur
            q = n // facteur
            return sorted(opti_rho_pollard(facteur, M) + opti_rho_pollard(q, M))
    
    # Si tous les x0 échouent, retourner n comme premier (ou utiliser naif fallback)
    return [n]

            
