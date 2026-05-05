import secrets
import math

def is_prime(n):
    """Test de primalité pour valider nos facteurs."""
    if n < 2: return False
    if n in (2, 3): return True
    if n % 2 == 0 or n % 3 == 0: return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True

def get_random_prime(lower, upper):
    """Trouve un nombre premier aléatoire dans une plage donnée."""
    while True:
        p = secrets.randbelow(upper - lower) + lower
        if p % 2 == 0: p += 1
        if is_prime(p):
            return p

def generate_dataset(modele="optimal_fermat"):
    dataset = {}
    
   # for digits in range(5, 16, 2):
    for digits in range(5,10):
        key = f"{digits}_chiffres"
        dataset[key] = []
        
        for _ in range(10): # 3 nombres par catégorie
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
                # est de taille moyenne (ex: racine quatrième de n)
                # On génère p beaucoup plus petit que q, mais pas trop "petit"
                p_size = int(10**(digits/4))
                p = get_random_prime(p_size, p_size * 2)
                q_size = int(10**digits // p)
                q = get_random_prime(q_size // 2, q_size)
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

# --- TESTS ---

