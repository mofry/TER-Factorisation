from math import *


def est_premier(n):
    if n < 2: return False
    if n == 2 or n == 3: return True
    if n % 2 == 0 or n % 3 == 0: return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True




def Fermat_Partiel(n) :
    

    a = isqrt(n)

    if a*a < n :
        a+=1 # dans le cas où on a pas un carré parfait


    b_square = a**2 - n

    while isqrt(b_square)**2 != b_square :
        a+=1
        b_square = a**2 - n

    b = isqrt(b_square)

   
 
    return a-b , a+b



def algo_Fermat(n):


    if n % 2 == 0:
        res = [2] + algo_Fermat(n // 2)
        return sorted(res)
    
    p , q = Fermat_Partiel(n)

    if p == 1 or q ==1 :
        return [n]


    
    else :


        res = (algo_Fermat(p) + algo_Fermat(q))

        return sorted(res)






def miller_rabin(n, k=10):  # Test de primalité ultra rapide
    if n <= 3: return n > 1
    if n % 2 == 0: return False
    
    # Trouver r et d tel que n - 1 = 2^r * d
    r, d = 0, n - 1
    while d % 2 == 0:
        r += 1
        d //= 2
    
    # Témoins de Miller
    for _ in range(k):
        import random
        a = random.randint(2, n - 2)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

"""def Fermat_Partiel(n):
    a = math.isqrt(n)
    if a*a < n:
        a += 1
    
    b_square = a**2 - n
    while True:
        b = math.isqrt(b_square)
        if b*b == b_square:
            return a - b, a + b
        
        # Optimisation : au lieu de recalculer a**2, on utilise la suite des impairs
        b_square += 2*a + 1
        a += 1

def algo_Fermat(n):
    if n % 2 == 0:
        return sorted([2] + algo_Fermat(n // 2))


    if miller_rabin(n):
        return [n]
    
    p, q = Fermat_Partiel(n)
    
    # On factorise récursivement
    return sorted(algo_Fermat(p) + algo_Fermat(q))

# TEST

    

#présenter ce que j'ai reelement compris du principe des algorithmes
#Présenter eventuellement les algorithmes
#Mettre en évidence les cas où on a une performance optimale pour chaque algo et expliquer pourquoi
#Montrer également les cas limites où c'est plus compliqué pour les algos
#Indiquer les points d'amélioration que j'ai en tête

    
"""

