import secrets
import math

def is_prime(n):
    """Test de primalité probabiliste rapide (Miller-Rabin) pour valider nos facteurs."""
    if n < 2: return False
    if n in (2, 3): return True
    if n % 2 == 0 or n % 3 == 0: return False
    
    # Écriture de n-1 = 2^s * d
    s = 0
    d = n - 1
    while d % 2 == 0:
        d //= 2
        s += 1
    
    # Témoins déterministes pour n < 2^64 (suffisant pour nos besoins)
    witnesses = [2, 3, 5, 7, 11, 13, 23]
    
    for a in witnesses:
        if a >= n: break
        x = pow(a, d, n)
        if x == 1 or x == n - 1: continue
        composite = True
        for r in range(1, s):
            x = (x * x) % n
            if x == n - 1:
                composite = False
                break
        if composite: return False
    return True

def get_random_prime(lower, upper):
    """Trouve un nombre premier aléatoire dans une plage donnée."""
    while True:
        p = secrets.randbelow(upper - lower) + lower
        if p % 2 == 0: p += 1
        if is_prime(p):
            return p

def generate_dataset(modele="random" , repetition = 5):
    dataset = {}
    
   # for digits in range(5, 16, 2):
    for digits in range(5,10):
        key = f"{digits}_chiffres"
        dataset[key] = []
        
        for _ in range(repetition):
            n = 0
            
            if modele == "optimal_fermat":
                # Facteurs TRÈS proches de la racine carrée
                root = int(10**((digits-1)/2))
                p = get_random_prime(root, root + 500)
                q = get_random_prime(p + 2, p + 500)
                n = p * q
                
            elif modele == "optimal_naif":
                # Un tout petit facteur (ex: entre 3 et 1000)
                # La division successive le trouvera immédiatement
                p = get_random_prime(3, 1000)
                # L'autre facteur est immense pour atteindre le nombre de chiffres
                upper_root = int(10**digits // p)
                q = get_random_prime(upper_root // 2, upper_root)
                n = p * q
                
            elif modele == "optimal_rho":
                # Pollard's Rho est efficace quand le plus petit facteur 
                # est de taille moyenne 
                # On génère p beaucoup plus petit que q, mais pas trop "petit"
                p_size = int(10**(digits/4))
                p = get_random_prime(p_size, p_size * 2)
                q_size = int(10**digits // p)
                q = get_random_prime(q_size // 2, q_size)
                n = p * q

            elif modele == "optimal_naif_avec_saut":
                # ZONE "BOUCLE D'OR" POUR LE SAUT ASCENDANT
                # On vise un ratio q/p d'environ 2.0 (entre 1.5 et 2.5).
                # Ton algo bat le naïf (car < 2.6) et bat Fermat (car > 1.5).
                
                # Pour n = p * q et q = 2p, on a n = 2 * p^2 => p = sqrt(n / 2)
                # On calcule la valeur cible de base (milieu de la taille demandée)
                base_val = 10**(digits - 1)
                
                # Astuce : int(v ** 0.5) marche bien, mais math.isqrt() 
                # est plus sûr pour les très grands entiers (30+ chiffres)
                import math
                p_approx = math.isqrt(int(base_val * 1.5))
                
                # On sélectionne p dans une marge de +/- 10% autour de p_approx
                p_min = int(p_approx * 0.9)
                p_max = int(p_approx * 1.1)
                p = get_random_prime(p_min, p_max)
                
                # On contraint q pour garantir ton ratio magique entre 1.5 et 2.5
                q_low = int(p * 1.5)
                q_high = int(p * 2.5)
                
                # Sécurité absolue : garantir que n aura EXACTEMENT 'digits' chiffres
                target_min = 10**(digits - 1)
                target_max = (10**digits) - 1
                
                q_low = max(q_low, target_min // p + 1)
                q_high = min(q_high, target_max // p)
                
                # Fallback au cas où la fenêtre de ratio empêcherait le bon nombre de chiffres
                if q_low > q_high:
                    q_low = target_min // p + 1
                    q_high = target_max // p
                    
                q = get_random_prime(q_low, q_high)
                n = p * q


            elif modele == "random":
                # On choisit une taille de chiffres pour p au hasard 
                # (entre 2 et la moitié du nombre total de chiffres + 1)
                target_min = 10**(digits - 1)
                target_max = (10**digits) - 1

                while True:
                    p_digits = secrets.randbelow(max(2, digits // 2)) + 2
                    p_low = 10**(p_digits - 1)
                    p_high = 10**p_digits
                    p = get_random_prime(p_low, p_high)

                    q_low = max(target_min // p, p)
                    q_high = target_max // p
                    if q_low >= q_high:
                        continue

                    q = get_random_prime(q_low, q_high)
                    n = p * q
                    if target_min <= n <= target_max:
                        break
            dataset[key].append(n)
            
    return dataset




# On crée un "moule" pour générer nos lignes
def creer_ligne(n_actuel, div1, div2, est_entier1, est_entier2):
    # Si div2 est fourni, on fait le calcul, sinon on met None ou "N/A"
    quotient_d2 = n_actuel / div2 if div2 is not None else None
    
    return {
        'Nombre_N': n_actuel,
        'Nombre_D1': div1,
        'Nombre_D2': div2, # Enregistre None dans le CSV (case vide dans Excel)
        'Quotient_N_D1': n_actuel / div1,
        'Quotient_N_D2': quotient_d2,
        'Est_Entier1': est_entier1,
        'Est_Entier2': est_entier2 if div2 is not None else False
    }
s = "hello"
print(s[2:4])

# --- TESTS ---

