from math import sqrt


def algo_naif(n):

    """ n un entier qui doit être 
    décomposé en produit de facteur premier"""
    i=2
    diviseurs = []
    while(i*i<=n):
        if (n%i==0):
            n=n//i
            diviseurs.append(i)
        elif (i%2==0) :
            i+=1
        else :
            i+=2
    if (n>1):
        diviseurs.append(n)
    return diviseurs



def algo_naif_rec(n):
    """Version itérative (compatible avec l'interface récursive)"""
    diviseurs = []
    

    while n % 2 == 0:
        diviseurs.append(2)
        n = n // 2
    
  
    d = 3
    while d * d <= n:
        while n % d == 0:
            diviseurs.append(d)
            n = n // d
        d += 2
    
    # Si n > 1, c'est un facteur premier restant
    if n > 1:
        diviseurs.append(n)
    
    return diviseurs


    

        
        






