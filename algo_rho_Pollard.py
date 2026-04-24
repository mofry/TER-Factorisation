from math import gcd 


def f(x):
    return x**2 +1

def algo_rho_pollard (n) :

    """
    on prend la fonction f : x--> x**2 -1

    x0 on le prend dans l'intervalle [0,n-1]

    """

    x = 1

    diviseurs = []

    for i in range(1,n):

        xn = f(x)
        x = f(x)
        yn = f(x) 

        #on évalue à chaque fois le pgcd de x-y et n pour
        #savoir si ya eu collision

        pgcd = gcd(abs(xn-yn),n) 

        if pgcd != 1 and pgcd < n :
            diviseurs.append(pgcd)
            diviseurs.append(n/pgcd)

            return diviseurs
    return 1

print(algo_rho_pollard(1768))
            
