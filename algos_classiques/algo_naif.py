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




    

        
        






