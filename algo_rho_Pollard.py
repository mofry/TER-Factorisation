from math import gcd 


def f(x , n):
    return (x**2 + 1) % n

def algo_rho_pollard (n) :

    """
    on prend la fonction f : x--> x**2 -1

    x0 on le prend dans l'intervalle [0,n-1]

    """

    x , y ,pgcd = 2,2,1
    diviseurs = []

    while pgcd == 1 :

        x = f(x , n)
        y = f(f(y , n) , n) 

        #on évalue à chaque fois le pgcd de x-y et n pour
        #savoir si ya eu collision

        pgcd = gcd(abs(x-y),n) 

        if pgcd == n:
            # Échec : il faudrait recommencer avec un x0 ou une fonction f différents
            return "Échec (collision totale)"
    diviseurs.append(pgcd)
    diviseurs.append(n/pgcd)

    return diviseurs
    

print(algo_rho_pollard(1768))
            
