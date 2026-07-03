import pandas as pd
import matplotlib.pyplot as plt
from math import ceil, floor , sqrt, isqrt
import os



def dernier_chiffres(n):


    
    base10 = [i for i in range(10)]

    base10_carre = [((j**2)% 10) for j in base10]
    
    dernier_chiffres_carres = [((j**2-(n%10)) % 10) for j in base10]

    tab = []

    N = len(base10)

#si j'ai un dernier chiffre carré à l'indice i je vais chercher tous les éléments de base 10 
#qui sont égaux à base1[i]
    for k in range(N):

        if(dernier_chiffres_carres[k] in base10_carre) :
            target = base10_carre[k]

            for l in range(N) :
                if base10_carre[l]== target:
                    
                    tab.append(base10[l])
    #tab nous renvoie les chiffres pour lesquels x doit se terminer




    return set(tab)


def opti_fermat_partiel(n):

    iterations = 0

    a = isqrt(n)
    terminaisons_autorisees = dernier_chiffres(n)

    if a * a < n :
        a += 1 # dans le cas où on a pas un carré parfait
    while (a % 10) not in terminaisons_autorisees:
        a += 1


    b_square = a**2 - n

    # La boucle principale de Fermat (C'est ici qu'on compte le travail)
    while isqrt(b_square)**2 != b_square:
        iterations += 1  # <--- 2. On compte l'itération !
        a += 1
        while (a % 10) not in terminaisons_autorisees:
            a += 1

        b_square = a**2 - n

    b = isqrt(b_square)
   
    # 3. On retourne un triplet (p, q, nombre d'itérations)
    return a - b, a + b, iterations



def opti_fermat(n):
    iterations_totales = 0  # Compteur global pour cet appel et ses enfants

    # Cas limites : 0 et 1 (éviter récursion infinie pour 0)
    if n <= 1:
        return [n], 0

    # Cas des nombres pairs
    if n % 2 == 0:
        iterations_totales += 1
        # On récupère le résultat ET les itérations du sous-appel
        facteurs_suivants, iters_suivantes = opti_fermat(n // 2)
        return sorted([2] + facteurs_suivants), iterations_totales + iters_suivantes
    
    # Appel de la fonction de calcul (qui renvoie maintenant 3 variables)
    p, q, iters_fermat = opti_fermat_partiel(n)
    
    # On ajoute les itérations faites par opti_fermat_partiel
    iterations_totales += iters_fermat

    # Condition d'arrêt (Nombre premier)
    if p == 1 or q == 1:
        return [n], iterations_totales
    
    else:
        # Appels récursifs sur les deux moitiés
        facteurs_p, iters_p = opti_fermat(p)
        facteurs_q, iters_q = opti_fermat(q)
        
        # On additionne tout le travail fait par les enfants
        iterations_totales += (iters_p + iters_q)

        res = facteurs_p + facteurs_q
        return sorted(res), iterations_totales








"""MAIN"""


