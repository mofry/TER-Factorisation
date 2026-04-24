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



def algo_Fermat_rec(n):

    if (est_premier(n)):

        return [n]
    
    else :

        p,q = Fermat_Partiel(n)

        res = (algo_Fermat_rec(p) + algo_Fermat_rec(q))

        return sorted(res)



    
        
    

# Format : (Nombre à factoriser, Liste des facteurs attendus)
test_nombres = [
    # --- Tests de base (Vérifie la récursion pour > 2 facteurs) ---
    15,          
    105,         
    1001,        
    
    # --- 4 chiffres (Efficacité maximale de Fermat) ---
    1147,        
    1763,        
    3961,        
    9991,        
    
    # --- Carrés parfaits (Vérifie si b = 0 est bien géré) ---
    1369,        
    9409,        
    
    # --- 5 et 6 chiffres (Mesure de la montée en charge) ---
    10403,       
    31621,       
    115939,      
    994009,      
    
    # --- 7 chiffres (Le vrai test de performance) ---
    1006009,     
    4000009,     
    9999991,     
    
    # --- Le test de sécurité (Nombre Premier) ---
    9973         
]


for i in test_nombres :

    print(algo_Fermat_rec(i))


    


