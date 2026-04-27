from math import sqrt, ceil 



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
    """
    L'algo de Fermat concerne que les nombres impairs.
    Il part du principe que tout nombre impair s'écrit 
    comme différence de 2 carrés.
    n**2 = a**2 - b**2
    """
   
    a = ceil(sqrt(n))
    b_square = a**2 - n

    while sqrt(b_square).is_integer() == False :
        a+=1
        b_square = a**2 - n

    b = sqrt(b_square)

   
 
    return a-b , a+b



def algo_Fermat(n):

    if (est_premier(n)):

        return [n]
    
    else :

        p,q = Fermat_Partiel(n)

        res = (algo_Fermat(p) + algo_Fermat(q))

        return sorted(res)



    
        
    



    


