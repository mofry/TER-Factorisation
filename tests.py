import pandas as pd
import matplotlib.pyplot as plt
from math import ceil, floor , sqrt
import os



from utils import generate_dataset, is_prime # Je suppose que ces imports fonctionnent de ton côté
from utils import creer_ligne
from courbes import afficher_courbes
from algo_Fermat import algo_Fermat
from opti_naif import *
from interpolation import interpolation_naif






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



# # 1. Génération ou récupération de ton dataset
# # (Assure-toi que les clés du dictionnaire commencent par un nombre, ex: "10_chiffres")
# dataset_test = generate_dataset("optimal_naif_avec_saut") 
# print(dataset_test)
# # 2. On regroupe tes fonctions (sans les appeler, on donne juste leur nom)
# mes_algorithmes = [algo_naif, opti_algo_naif_saut_pair]

# # 3. On définit les noms qui apparaîtront dans la légende du graphique
# mes_noms = ["algo_naif", "opti_naif2"]

# # 4. On lance l'affichage (Je te conseille l'échelle logarithmique)
# afficher_courbes(
#     algos=mes_algorithmes,
#     noms=mes_noms,
#     dataset=dataset_test,
#     log_scale=False,  
#     timeout=60 ,      
#     mode = "iterations"
# )

def calcul_gain(algo1, algo2):
    dataset = generate_dataset("optimal_naif_avec_saut")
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
print(calcul_gain(opti_algo_naif_saut_pair , interpolation_naif))




