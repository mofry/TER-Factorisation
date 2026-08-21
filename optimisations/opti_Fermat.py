from math import ceil, floor , sqrt, isqrt
import os



def k_derniers_chiffres(n, k):
    modulo = 10**k
    
    # 1. On génère tous les carrés possibles modulo 10^k
    # On utilise un "set" (ensemble) pour que la recherche soit ultra rapide
    carres_possibles = {(y**2) % modulo for y in range(modulo)}
    
    candidats_x = []
    
    # 2. On teste chaque terminaison x possible de 0 à (10^k - 1)
    for x in range(modulo):
        # Si (x^2 - n) modulo 10^k donne un carré valide
        if ((x**2 - (n % modulo)) % modulo) in carres_possibles:
            candidats_x.append(x)
            
    return set(candidats_x)

def opti_fermat_partiel(n,k):

    iterations = 0

    a = isqrt(n)
    terminaisons_autorisees = k_derniers_chiffres(n,k)
    modulo = 10**k

    if a * a < n :
        a += 1 # dans le cas où on a pas un carré parfait
    while (a % modulo) not in terminaisons_autorisees:
        a += 1


    b_square = a**2 - n

    # La boucle principale de Fermat (C'est ici qu'on compte le travail)
    while isqrt(b_square)**2 != b_square:
        iterations += 1  # <--- 2. On compte l'itération !
        a += 1
        while (a % modulo) not in terminaisons_autorisees:
            a += 1

        b_square = a**2 - n

    b = isqrt(b_square)
   
    # 3. On retourne un triplet (p, q, nombre d'itérations)
    return a - b, a + b, iterations



def opti_fermat(n,k):
    iterations_totales = 0  # Compteur global pour cet appel et ses enfants

    # Cas limites : 0 et 1 (éviter récursion infinie pour 0)
    if n <= 1:
        return [n], 0

    # Cas des nombres pairs
    if n % 2 == 0:
        iterations_totales += 1
        # On récupère le résultat ET les itérations du sous-appel
        facteurs_suivants, iters_suivantes = opti_fermat(n // 2,k)
        return sorted([2] + facteurs_suivants), iterations_totales + iters_suivantes
    
    # Appel de la fonction de calcul (qui renvoie maintenant 3 variables)
    p, q, iters_fermat = opti_fermat_partiel(n,k)
    
    # On ajoute les itérations faites par opti_fermat_partiel
    iterations_totales += iters_fermat

    # Condition d'arrêt (Nombre premier)
    if p == 1 or q == 1:
        return [n], iterations_totales
    
    else:
        # Appels récursifs sur les deux moitiés
        facteurs_p, iters_p = opti_fermat(p,k)
        facteurs_q, iters_q = opti_fermat(q,k)
        
        # On additionne tout le travail fait par les enfants
        iterations_totales += (iters_p + iters_q)

        res = facteurs_p + facteurs_q
        return sorted(res), iterations_totales








"""MAIN"""

if __name__ == "__main__":
    print(k_derniers_chiffres(1003, 1))

