from math import sqrt, ceil



def algo_Fermat(n) :
    """
    L'algo de Fermat concerne que les nombres impairs.
    Il part du principe que tout nombre impair s'écrit 
    comme différence de 2 carrés.
    n**2 = a**2 - b**2
    """
    diviseurs = []
    a = ceil(sqrt(n))
    b_square = a**2 - n

    while sqrt(b_square).is_integer() == False :
        a+=1
        b_square = a**2 - n

    b = sqrt(b_square)

    diviseurs.append(a-b)
    diviseurs.append(a+b)
    
 
    return diviseurs

print(algo_Fermat(1432))


    


