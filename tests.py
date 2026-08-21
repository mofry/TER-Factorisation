from math import ceil, floor , sqrt
import os



from utils import generate_dataset, is_prime # Je suppose que ces imports fonctionnent de ton côté
from utils import creer_ligne
from optimisations.courbes import afficher_courbes
from algos_classiques.algo_Fermat import algo_Fermat
from algos_classiques.algo_rho_Pollard import algo_rho_pollard
from optimisations.opti_naif import *
from interpolation import interpolation_naif
from optimisations.opti_Fermat import *
from optimisations.opti_rho_polard import opti_rho_pollard
from algo_crible_algebrique import algo_crible_quadratic,algo_crible_quadratic_optimise






# dataset_test_opti_naif = generate_dataset("random")
# #print(dataset_test_opti_naif)
# nombres = []
# cmp = 0
# for cle in dataset_test_opti_naif.keys():
#     print(dataset_test_opti_naif['5_chiffres'])
#     nombres += [k for k in dataset_test_opti_naif[cle]]
# print(len(nombres))
# for n in nombres :
#     if opti_algo_naif_saut_pair(n)[1] > interpolation_naif(n)[1]:
#         cmp+=1
#         print(f"{opti_algo_naif_saut_pair(n)} , {interpolation_naif(n)}")
# print(cmp)



# 1. Génération ou récupération de ton dataset
# (Assure-toi que les clés du dictionnaire commencent par un nombre, ex: "10_chiffres")
dataset_test = generate_dataset("optimal_naif_avec_saut") 
print(dataset_test)

# Wrapper pour fixer k dans opti_fermat
def opti_fermat_k(k):
    def algo(n):
        return opti_fermat(n, k)
    algo.__name__ = f"opti_fermat_k{k}"
    return algo

def opti_rho_M(M):
    def algo(n):
        return opti_rho_pollard(n, M)
    algo.__name__ = f"opti_rho_pollard{M}"
    return algo

def roue_de_factorisation(base):
    def algo(n):
        return roue_de_factorisation_generale(n, base)
    algo.__name__ = f"roue de factorisation{base}"
    return algo

# 2. On regroupe tes fonctions (sans les appeler, on donne juste leur nom)
mes_algorithmes = [
algo_naif,
amelioration_avec_pente,
interpolation_naif


]

# 3. On définit les noms qui apparaîtront dans la légende du graphique
mes_noms = [
"Algo naïf initial",
"Optimisation avec pente",
"Optimisation par interpolation"



      
]

# 4. On lance l'affichage (Je te conseille l'échelle logarithmique)
# Exemple existant (Fermat) — on commente pour lancer la série Pollard-Rho
afficher_courbes(
    algos=mes_algorithmes,
    noms=mes_noms,
    dataset=dataset_test,
    log_scale=True,
    timeout=120,
    mode = "iterations"
)

# --- Nouvelle expérience : opti_rho_pollard avec plusieurs valeurs de M ---
M_values = [1, 5, 10, 20, 50, 100]
algos_M = [opti_rho_M(M) for M in M_values]
noms_M = [f"opti_rho_M={M}" for M in M_values]

"""afficher_courbes(
    algos=algos_M,
    noms=noms_M,
    dataset=dataset_test,
    log_scale=True,
    timeout=180,
    mode="temps"
)"""

def calcul_gain(algo1, algo2):
    dataset = generate_dataset("optimal_fermat")
    cmp1 = 0
    cmp2 = 0
    
    # Calcul dynamique et sûr du nombre total d'éléments dans le dictionnaire
    total = sum(len(valeurs) for valeurs in dataset.values())
    
    for cle in dataset.keys():
        for n in dataset[cle]:
            cmp1 += algo1(n)[1]
            cmp2 += algo2(n)[1]
            
    Ia = cmp1 / total
    Ib = cmp2 / total

    # Calcul du gain en pourcentage (avec le signe de multiplication)
    gain = (1 - Ib / Ia) * 100
    
    # On retourne le gain, les itérations moyennes A et les itérations moyennes B
    return gain
#print(calcul_gain(algo_Fermat , opti_fermat_k(3)))




