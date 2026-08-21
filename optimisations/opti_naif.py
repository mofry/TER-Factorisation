from math import ceil, floor , sqrt
import math
import os

# pandas / matplotlib / courbes ne servent qu'aux fonctions d'analyse CSV et de
# tracé situées dans ce fichier. On les rend optionnels pour que les algorithmes
# restent importables (par ex. depuis `bench.py`) sans ces dépendances.
try:
    import pandas as pd
except ImportError:  # pragma: no cover
    pd = None
try:
    import matplotlib.pyplot as plt
except ImportError:  # pragma: no cover
    plt = None
try:
    from optimisations.courbes import afficher_courbes
except ImportError:  # pragma: no cover
    afficher_courbes = None

from utils import generate_dataset, is_prime # Je suppose que ces imports fonctionnent de ton côté
from utils import creer_ligne
from algos_classiques.algo_Fermat import algo_Fermat


# ---------------------------------------------------------------------------
# Trace CSV des algorithmes
# ---------------------------------------------------------------------------
# Les algorithmes de ce fichier enregistrent, pour chaque division testée, une
# ligne de trace qu'ils déversent ensuite dans un CSV. C'est précieux pour
# analyser un nombre en particulier, mais c'est ruineux quand on mesure les
# performances : on chronomètre alors la construction du tableau et l'écriture
# disque plutôt que l'algorithme lui-même.
#
# Chaque `tableau.append(...)` est donc gardé par `if TRACE_CSV:` — ainsi, quand
# la trace est éteinte, ni le dictionnaire ni les divisions qu'il contient ne
# sont calculés. Pour la réactiver :
#     import opti_naif
#     opti_naif.TRACE_CSV = True
TRACE_CSV = False


def _ecrire_trace(tableau, chemin):
    """Écrit la trace sur disque, si elle est activée et non vide."""
    if not (TRACE_CSV and tableau):
        return
    if pd is None:
        print(f"[trace] pandas absent : {chemin} n'a pas été écrit.")
        return
    pd.DataFrame(tableau).to_csv(chemin, sep=';', index=False, decimal=',')


#mon but c'est de représenter le nombre d'itérations économisées par l'algo. j'aurai en abscice les nombres de data et 
#en ordonnée le nombre d'itérations que j'ai effectué
#ensuite je vais intégrer cela dans mon algorithme naif 





def opti_divisions_successives(data) : 

    """data represente ici un dataframe 
    avec une liste de nombres"""

    


    resultats = []
    resultats_quotient = []
    diviseurs_naif = []
    diviseurs_opti_naif = []

    # 2. On parcourt chaque colonne du DataFrame
    for col in data.columns:
        # On parcourt chaque nombre de la colonne
        for number in data[col]:
            
            # J'ai mis 'continue' au lieu de 'break' pour passer au nombre suivant 
            # plutôt que de stopper complètement la boucle de la colonne
            if is_prime(number):
                continue 

            limit = int(number / 2) + 1

            # --- PARTIE 1 : Méthode Naïve  ---
            for k in range(2, limit):
                if k == 2:
                    ecart = 0
                else:
                    ecart = (number/(k-1)) - (number/k)

                resultats.append({
                    'Colonne_Origine': col,
                    'Nombre_N': number,
                    'Nombre_K': k,
                    'Quotient_N_K': number / k,
                    'Partie_entiere': floor(number/k),
                    'Est_Entier': (number % k == 0),
                    'Ecart': ecart,
                })

                if (number % k == 0) : diviseurs_naif.append(number/k)



            # --- PARTIE 2 : Méthode avec sauts par la dérivée  ---
            k = 2
            while k < limit:
                quotient = number / k
                partie_decimale = quotient - floor(quotient)
                est_entier = (number % k == 0)

                # 1. On enregistre le quotient qu'on vient de calculer
                resultats_quotient.append({
                    'Colonne_Origine': col,
                    'Nombre_N': number,
                    'Nombre_K': k,
                    'Quotient_N_K': quotient,
                    'Est_Entier': est_entier,
                    'Partie_decimale' : (number/k) - floor(number/k),
                    'Pente_max' : number/k**2
                    
        
                })

                # Si on tombe sur un entier, on a un facteur, on avance normalement
                if est_entier:
                    diviseurs_opti_naif.append(number/k)
                    k += 1
                    
                    continue

                # 2. Application du critère de la dérivée
                pente_max = number / (k**2)
                
                # Si la partie décimale est supérieure à la chute maximale prévue...
                if partie_decimale > pente_max:
                
                    saut = floor(partie_decimale / pente_max)
                    
                    # On saute directement de ce montant (minimum 1)
                    k += max(1, saut)
                else:
                    # On est trop proche de la prochaine partie entière, on avance d'un pas
                    k += 1

            if diviseurs_naif == diviseurs_opti_naif:
                print(f"✅ Succès pour {number} : Les deux méthodes ont trouvé {diviseurs_opti_naif}")
            else:
                print(f"❌ ERREUR pour {number} ! ")
                print(f"Naïf a trouvé : {diviseurs_naif}")
                print(f"Opti a trouvé : {diviseurs_opti_naif}")
            diviseurs_opti_naif = []
            diviseurs_naif = []


#Création du dataframe resultant

    df_final = pd.DataFrame(resultats)
    df_final_quotient = pd.DataFrame(resultats_quotient)


    df_final.to_csv("./divisions_successives.csv", sep=';', index=False, decimal=',')
    df_final_quotient.to_csv("./opti_divisions_successives.csv", sep=';', index=False, decimal=',')
    print("Analyse terminée. Fichiers générés et sauts calculés !")


    # 1. On compte le nombre d'étapes (lignes) calculées pour chaque Nombre N
    iterations_naif = df_final.groupby('Nombre_N').size()
    iterations_opti = df_final_quotient.groupby('Nombre_N').size()

    # 2. On rassemble ça dans un petit tableau comparatif
    df_compare = pd.DataFrame({
        'Naïf': iterations_naif,
        'Optimisé': iterations_opti
    }).reset_index()

    # 3. Calcul mathématique du gain en pourcentage
    df_compare['Gain (%)'] = (1 - df_compare['Optimisé'] / df_compare['Naïf']) * 100
    
    # On s'assure que les nombres sont bien triés du plus petit au plus grand
    df_compare = df_compare.sort_values(by='Nombre_N')

    # 4. Création du graphique
    plt.figure(figsize=(12, 6))

    # Astuce : si tu as peu de nombres (moins de 30), on fait des barres (plus joli).
    # Si tu as un gros fichier avec beaucoup de nombres, on fait une courbe (plus lisible).
    if len(df_compare) <= 30:
        plt.bar(df_compare['Nombre_N'].astype(str), df_compare['Gain (%)'], color='royalblue', edgecolor='black')
        plt.xticks(rotation=45)
    else:
        plt.plot(df_compare['Nombre_N'], df_compare['Gain (%)'], color='royalblue', marker='o', linestyle='-', markersize=4)

    # 5. Esthétique du graphique
    plt.xlabel('Nombre testé (N)', fontsize=12)
    plt.ylabel('Itérations économisées (%)', fontsize=12)
    plt.title("Efficacité de l'algorithme : Gain par rapport à la méthode naïve", fontsize=14, fontweight='bold')
    
    # On bloque l'axe Y entre 0 et un peu plus de 100% pour que ce soit clair
    plt.ylim(0, 105) 
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Ajuste les marges pour ne rien couper et affiche le graphique
    plt.tight_layout()
    plt.show()






"""def opti_algo_naif(n):

    diviseurs = []
    tableau = []
    
    # 1. Extraction des facteurs 2
    d = 2
    while n % 2 == 0:
        diviseurs.append(2)
        tableau.append({
            'Nombre_N': n,
            'Nombre_D': d,
            'Quotient_N_D': n / d,
            'Est_Entier': True,
            'Partie_decimale': 0.0,
            'Pente_max': n / (d**2)
        })
        n = n // 2

    # Log de fin du traitement du 2
    tableau.append({
        'Nombre_N': n,
        'Nombre_D': d,
        'Quotient_N_D': n / d,
        'Est_Entier': (n % d == 0),
        'Partie_decimale': (n/d) - floor(n/d),
        'Pente_max': n / (d**2)
    })
    
    # 2. Méthode de saut (Zone k > sqrt(n))
    # On commence bien à la racine carrée
    d = floor(sqrt(n))
  #  print(f"Début de la recherche à la racine carrée d = {d}")
    if d%2==0 :
        d+=1
    # On cherche jusqu'à n//2 (car au-delà, aucun diviseur n'est possible sauf n lui-même)
    limite = n // 2
    
    while d <= limite:
        # Si d trouve un diviseur
        #while n % d == 0:
        if n%d == 0 :
            diviseurs.append(d)
            diviseurs.append(n//d)
            tableau.append({
                'Nombre_N': n,
                'Nombre_D': d,
                'Quotient_N_D': n / d,
                'Est_Entier': True,
                'Partie_decimale': 0.0,
                'Pente_max': n / (d**2)
            })
            n = n // d
            limite = n // 2  # On réduit dynamiquement la limite si n diminue

        # Log à chaque étape pour ton CSV
        pente_max = n / (d**2)
        partie_decimale = (n/d) - floor(n/d)
        
        tableau.append({
            'Nombre_N': n,
            'Nombre_D': d,
            'Quotient_N_D': n / d,
            'Est_Entier': (n % d == 0),
            'Partie_decimale': partie_decimale,
            'Pente_max': pente_max
        })

        # APPLICATION DU SAUT (Sécurisée en Entier)
        if partie_decimale > pente_max:
            # CORRECTION : On utilise floor() pour avoir un saut ENTIER
            saut = floor(partie_decimale / pente_max)
            d += max(1, saut)
        else:
            d += 2

    # 3. Si n > 1 à la fin, c'est le facteur premier restant
    if n > 1:
        diviseurs.append(n)
    
    # Sauvegarde dans le CSV
    _ecrire_trace(tableau, "./opti_naif.csv")
    
    return diviseurs

"""






def amelioration_avec_pente(n):
    """Renvoie (diviseurs, nombre_d_iterations) pour pouvoir tracer les courbes.

    L'algorithme garde la même logique de saut par pente, mais compte explicitement
    chaque tentative de test sur un candidat d.
    """
    diviseurs = []
    iteration = 0

    if n < 2:
        return [], 0

    if n % 2 == 0:
        return [2, n // 2], 1

    d = ceil(sqrt(n))

    if d % 2 == 0:
        d += 1

    limite = n // 3

    while d <= limite:
        iteration += 1

        if n % d == 0:
            q = d
            p = n // d

            diviseurs.append(p)
            diviseurs.append(q)
            break

        pente_max = n / (d**2)
        partie_decimale = (n / d) - floor(n / d)
        quotient_entier = n // d
        distance_verticale = 0

        if quotient_entier % 2 == 0:
            distance_verticale = partie_decimale + 1
        else:
            distance_verticale = partie_decimale

        if partie_decimale > pente_max:
            saut = floor(distance_verticale / pente_max)
            d += max(1, saut)
            if d % 2 == 0:
                d += 1
        else:
            d += 2

    if not diviseurs:
        diviseurs = [1, n]

    return diviseurs, iteration








def opti_algo_naif_saut_pair(n):
    diviseurs = []
    tableau = []
    iteration = 0
    
    if n < 2:
        return [], 0


    if n % 2 == 0:
        iteration += 1
        return [2, n // 2], iteration


    d = ceil(sqrt(n))
    

    if d % 2 == 0:
        d += 1
        

    limite = n // 3 
    
    while d <= limite:
        iteration += 1
        

        if n % d == 0:
            q = d          
            p = n // d     
            
            diviseurs.append(p)
            diviseurs.append(q)
            
            if TRACE_CSV:
                tableau.append({
                    'Nombre_N': n,
                    'Nombre_D': d,
                    'Quotient_N_D': p,
                    'Est_Entier': True,
                    'Partie_decimale': 0.0,
                    'Pente_max': n / (d**2)
                })
            break 
            

        pente_max = n / (d**2)
        partie_decimale = (n / d) - floor(n / d)
        quotient_entier = n//d
        distance_verticale = 0
        
        if TRACE_CSV:
            tableau.append({
                'Nombre_N': n,
                'Nombre_D': d,
                'Quotient_N_D': n / d,
                'Est_Entier': False,
                'Partie_decimale': partie_decimale,
                'Pente_max': pente_max
            })

        if quotient_entier % 2 == 0 :
            distance_verticale = partie_decimale + 1
        else :
            distance_verticale = partie_decimale



        if partie_decimale > pente_max :

            saut = floor(distance_verticale / pente_max)
            d += max(1, saut)
   
            if d % 2 == 0:
                d += 1
  
        else :
            d += 2 

    
    if not diviseurs:
        diviseurs = [1, n]

    # Sauvegarde
    _ecrire_trace(tableau, "./opti_ascendant_saut.csv")
    
    return diviseurs, iteration




def algo_naif(n):
    """Version itérative (compatible avec l'interface récursive)"""
    diviseurs = []
    tableau = []
    iteration = 0
    
    d = 2
    while n % 2 == 0:
        iteration+=1
        diviseurs.append(2)

        if TRACE_CSV:
            tableau.append({

                        'Nombre_N': n,
                        'Nombre_D': d,
                        'Quotient_N_D': n / d,
                        'Est_Entier': (n % d == 0),
                    
                })
        n = n // 2

    if TRACE_CSV:
        tableau.append({

                        'Nombre_N': n,
                        'Nombre_D': d,
                        'Quotient_N_D': n / d,
                        'Est_Entier': (n % d == 0),
                    
                })
    
    d = 3
    while d * d <= n:
        iteration += 1
        while n % d == 0:
       
            diviseurs.append(d)
            iteration += 1

            if TRACE_CSV:
                tableau.append({

                        'Nombre_N': n,
                        'Nombre_D': d,
                        'Quotient_N_D': n / d,
                        'Est_Entier': (n % d == 0),
                    
                })
            n = n // d

        if TRACE_CSV:
            tableau.append({

                'Nombre_N': n,
                'Nombre_D': d,
                'Quotient_N_D': n / d,
                'Est_Entier': (n % d == 0),
                    
                })
        d += 2
    # Si n > 1, c'est un facteur premier restant
    if n > 1:
        diviseurs.append(n)

    _ecrire_trace(tableau, "./naif.csv")

    
    return diviseurs ,iteration


    
 











def test_validation_algorithme(nombres_a_tester):


        for n in nombres_a_tester:
            # 1. On stocke tous les diviseurs trouvés par la méthode naïve (lente mais sûre)
            diviseurs_naifs = algo_naif(n)[0]
        
                    
            # 2. On stocke tous les diviseurs trouvés par ta méthode optimisée (avec sauts)
            diviseurs_opti = opti_algo_naif(n)[0]

            # 3. LE VERDICT
            if diviseurs_naifs == diviseurs_opti:
                print(f"✅ Succès pour {n} : Les deux méthodes ont trouvé {diviseurs_opti}")
            else:
                print(f"❌ ERREUR pour {n} ! ")
                print(f"Naïf a trouvé : {diviseurs_naifs}")
                print(f"Opti a trouvé : {diviseurs_opti}")
                # Si cela arrive, c'est que l'algo a un bug !











def roue_de_factorisation_base30(n , base = [2,3,5]):
    #Version itérative (compatible avec l'interface récursive)
    diviseurs = []
    tableau = []

    tableau_saut = [4, 2, 4, 2, 4, 6, 2, 6]
    taille_saut = len(tableau_saut)
    indice_saut = 0
    rayon = 1

    for j in base :
        while n%j == 0 :
            diviseurs.append(j)
            n = n//j

        rayon *= j


    d1 = 7


    while d1 * d1 <= n :
        while n % d1 == 0:
            diviseurs.append(d1)
            if TRACE_CSV:
                tableau.append(creer_ligne(n, d1, None, True, None))
    
            n = n // d1


        if TRACE_CSV:
            tableau.append(creer_ligne(n, d1, None, n%d1==0, None))



        d1 += tableau_saut[indice_saut]
        indice_saut+=1

        if indice_saut == taille_saut :
            indice_saut = 0
        



        # Si n > 1, c'est un facteur premier restant
    if n > 1:
        diviseurs.append(n)

    _ecrire_trace(tableau, "./base30_naif_roue_factorisation.csv")

    return diviseurs

        
def roue_de_factorisation_base6(n , base = [2,3]):
    #Version itérative (compatible avec l'interface récursive)
    diviseurs = []
    tableau = []
    rayon = 1

    for j in base :
        while n%j == 0 :
            diviseurs.append(j)
            n = n//j

        rayon *= j



    d1 = rayon - 1
    d2 = rayon + 1

        
    

        
    while d1 * d1 <= n:
        while n % d1 == 0:
            diviseurs.append(d1)
            if TRACE_CSV:
                tableau.append(creer_ligne(n, d1, d2, True, n%d2==0))
    
            n = n // d1

        while n % d2 == 0:
            diviseurs.append(d2)

            if TRACE_CSV:
                tableau.append(creer_ligne(n, d1, d2, n%d1==0, True))
            n = n // d2


        if TRACE_CSV:
            tableau.append(creer_ligne(n, d1, d2, n%d1==0, n%d2==0))
    

        d1 += rayon
        d2 += rayon
        # Si n > 1, c'est un facteur premier restant
    if n > 1:
        diviseurs.append(n)

    _ecrire_trace(tableau, "./naif_roue_factorisation.csv")

    return diviseurs






def roue_de_factorisation_generale(n, base):
    diviseurs = []

    # Traitement de la base et calcul de la circonférence
    circonference = 1
    for p in base:
        circonference *= p
        # On extrait les facteurs s'ils divisent n
        while n % p == 0:
            diviseurs.append(p)
            n = n // p

    # Génération dynamique de la roue
    # 1. On liste les entiers (à partir de 1) qui ne sont pas divisibles par la base.
    # math.gcd(i, circonference) == 1 signifie "i et la circonférence sont premiers entre eux"
    copremiers = [i for i in range(1, circonference + 1) if math.gcd(i, circonference) == 1]

    # 2. On calcule les sauts (l'écart entre chaque entier valide)
    tableau_saut = []
    for i in range(len(copremiers) - 1):
        tableau_saut.append(copremiers[i + 1] - copremiers[i])

    # Le dernier saut doit reboucler du dernier élément vers le "1" du cycle suivant
    # Exemple pour base 30 : de 29 au prochain (31), le saut est (30 + 1) - 29 = 2
    tableau_saut.append(circonference + 1 - copremiers[-1])

    taille_saut = len(tableau_saut)

    # Application de la roue
    # Le premier diviseur potentiel à tester
    d = 1 + tableau_saut[0]

    # L'indice du prochain saut à appliquer
    indice_saut = 1 % taille_saut

    while d * d <= n:
        while n % d == 0:
            diviseurs.append(d)
            n = n // d

        # On passe au candidat suivant en utilisant le tableau des sauts
        d += tableau_saut[indice_saut]

        # On avance dans le tableau en bouclant si on arrive à la fin
        indice_saut = (indice_saut + 1) % taille_saut

    # S'il reste un facteur premier (n > 1)
    if n > 1:
        diviseurs.append(n)

    return diviseurs







    








#################################################
###############ZONE DE TEST####################
##############################################









#Comparaison méthode naive avec naive version roue
"""diviseurs = roue_de_factorisation(13 , [2,3])
print(f"roue de factorisation {diviseurs}")

div_naif = algo_naif(250099) 
print(f"algo naif {div_naif}")"""




#VISUALISATION


"""
# 1. Génération ou récupération de ton dataset
# (Assure-toi que les clés du dictionnaire commencent par un nombre, ex: "10_chiffres")
dataset_test = generate_dataset("random") 
print(dataset_test)
# 2. On regroupe tes fonctions (sans les appeler, on donne juste leur nom)
mes_algorithmes = [roue_de_factorisation_base6, roue_de_factorisation_base30]

# 3. On définit les noms qui apparaîtront dans la légende du graphique
mes_noms = ["base6", "base30"]

# 4. On lance l'affichage (Je te conseille l'échelle logarithmique)
afficher_courbes(
    algos=mes_algorithmes,
    noms=mes_noms,
    dataset=dataset_test,
    log_scale=False,  # Très important en factorisation pour voir les écarts !
    timeout=60 ,      # Stoppe le test si un nombre prend plus de 60 secondes
    mode = "iterations"
)











"""


"""

data = pd.DataFrame({'nombres': [
     250099, 
    10006,
    2643,
    10000
]}) 

exp = [["Semi-premier (Facteurs très proches)", 25009997, 4999, 5003],
    ["Semi-premier (Facteurs écartés)", 1000679, 139, 7199],
    ["Nombre Premier (Pire des cas)", 1000003, 1, 1000003],
    ["Carré Parfait", 1000000, 1000, 1000]]


facteurs_proches = generate_dataset ("optimal_fermat")
print(facteurs_proches)

diviseurs_opti= opti_algo_naif(490261)
#opti_divisions_successives(data)
diviseurs_naif = algo_naif(250099)

print(f"algo naif optimisé {diviseurs_opti}")
print(f"algo naif {diviseurs_naif}")






# Ton dictionnaire de données fourni par generate_dataset
dataset = generate_dataset("optimal_fermat")

# 1. Extraction et tri de tous les nombres
tous_les_nombres = []
for liste in dataset.values():
    tous_les_nombres.extend(liste)
tous_les_nombres.sort()

ordonnees_naif = []
ordonnees_opti = []
abscisses_nombres = []

# 2. Collecte des itérations via TES fonctions
for n in tous_les_nombres:
    # Exécution de tes algos (génère les fichiers CSV)
    algo_naif(n)
    opti_algo_naif(n)
    
    # Lecture de la taille de tes fichiers CSV pour avoir le nombre d'itérations
    if os.path.exists("./naif.csv") and os.path.exists("./opti_naif.csv"):
        it_naif = len(pd.read_csv("./naif.csv", sep=';'))
        it_opti = len(pd.read_csv("./opti_naif.csv", sep=';'))
        
        ordonnees_naif.append(it_naif)
        ordonnees_opti.append(it_opti)
        abscisses_nombres.append(str(n))

# 3. Tracé des courbes
plt.figure(figsize=(12, 6))

plt.plot(abscisses_nombres, ordonnees_naif, color='red', marker='x', label='Méthode Naïve')
plt.plot(abscisses_nombres, ordonnees_opti, color='blue', marker='o', label='Méthode Naïve Optimisée')

plt.yscale('log') # Échelle log pour absorber l'écart entre 5 et 9 chiffres
plt.xlabel('Nombres semi-premiers testés')
plt.ylabel("Nombre d'itérations (Échelle Log)")
plt.title("Comparaison du nombre d'itérations (Facteurs proches)")
plt.xticks(rotation=45, ha='right')
plt.grid(True, which="both", linestyle='--', alpha=0.5)
plt.legend()

plt.tight_layout()
plt.show()
"""