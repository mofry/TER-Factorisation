from optimisations.opti_naif import *

from math import ceil, sqrt


"""def interpolation_naif(n):


    diviseurs = []
    tableau = []
    iteration = 1


    if n<2 :
        return [1]
    
    if n%2==0:

        return [2,n//2] , iteration
    
    d = ceil(sqrt(n))
    if d % 2 == 0:
        d+=1
    limite = n//2

    liste_saut = []

    while d <= limite :

        if n%d == 0 :
            
            
            p = n//d
            q = d

            return [p,q] , iteration

        #Processus d'interpolation

        if iteration == 1:
            d+=2
            iteration+=1

            if n%d == 0:
                return [n//d , d], iteration
            liste_saut.append(d)
            
            pente = (n//d - n//(d-2)) / 2

            if (n//d % 2 == 0) :

                d = (1/pente) * ((n//d - 1)- n//(d-2)) + d-2
                
            else :
                d = (1/pente) * ((n//d)- n//(d-2)) + d-2

            liste_saut .append(d)



            continue

        liste_saut[0] = liste_saut[1]
        liste_saut[1] = d

        k1 , k2 = liste_saut[0] , liste_saut[1]
        q1 , q2 = n//k1 , n//k2
        

        pente = (q2 - q1) / (k2 - k1)

        if q2 % 2 == 0:
            d = (1/pente) * (floor(q2) - 1 - q1) + k1
        else :
            d = (1/pente) * (floor(q2)  - q1) + k1


"""




def interpolation_naif(n):
    # Gestion des cas de base
    if n < 2:
        return [1]
        
    iteration = 1
    if n % 2 == 0:
        return [2, n // 2], iteration
    

    d = ceil(sqrt(n))
    if d % 2 == 0:
        d += 1
        
    limite = n // 3


    k_prec = d
    q_prec = n / d

    while d <= limite:
        

        if n % d == 0:
            return [n // d, d], iteration


        k_actuel = d
        q_actuel = n / d

        # 3. Phase d'amorçage
        if iteration == 1:

            d += 2
            iteration += 1
            continue


        delta_q = q_actuel - q_prec
        delta_k = k_actuel - k_prec


        if delta_q == 0:
            k_prec = k_actuel
            q_prec = q_actuel
            d += 2
            iteration += 1
            continue

        pente = delta_q / delta_k


        if floor(q_actuel) % 2 == 0:
            q_cible = floor(q_actuel) - 1  
        else:
            q_cible = floor(q_actuel)

        # (Calcul de l'interpolation)

        nouveau_d = int((q_cible - q_prec) / pente + k_prec)


        if nouveau_d <= d:
            nouveau_d = d + 2
            

        if nouveau_d % 2 == 0:
            nouveau_d += 1


        k_prec = k_actuel
        q_prec = q_actuel
        
        d = nouveau_d
        iteration += 1


    return [1, n], iteration



    
