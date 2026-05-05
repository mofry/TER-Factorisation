import time
import sys
import os
import signal
import json
import matplotlib.pyplot as plt
import datetime
sys.setrecursionlimit(10000)  # Augmenter la limite de récursion pour les grands nombres
from algo_naif import *
from algo_Fermat import *
from algo_rho_Pollard import *
from dataset import *







def handler(signum , frame) :
    raise TimeoutError("Temps limite d'execution atteint")


def est_carre(dataset , cle) : 
    cmp = 0
    for i in dataset[cle] :
        if sqrt(i).is_integer():

            cmp+=1
    return cmp





def temps_moyen(algo, valeurs, timeout=120):
    if not valeurs:
        return 0.0

    signal.signal(signal.SIGALRM, handler)
    signal.alarm(timeout)
    try:
        start = time.perf_counter()
        for valeur in valeurs:
            algo(valeur)
        end = time.perf_counter()
        signal.alarm(0)
        return (end - start) / len(valeurs)
    except TimeoutError:
        signal.alarm(0)
        print(f"    {algo.__name__} sur cette catégorie a dépassé {timeout}s")
        return None


def trier_categories(dataset):
    """Trie les catégories par nombre de chiffres (croissant)"""
    return sorted(dataset.keys(), key=lambda cle: int(cle.split('_')[0]))
# la fonction trie les clés du dataset dans l'ordre croissant 
# .split('_') permet de construire une liste en à partir des éléments séparés pas le '_'


def temps_par_categorie(algos, dataset, categories=None, timeout=120):
    if categories is None:
        categories = trier_categories(dataset)

    # On crée une structure pour stocker les résultats par algo
    # { "algo_naif": [tps_cat1, tps_cat2, ...], "algo_Fermat": [...] }
    resultats = {algo.__name__: [] for algo in algos}

    print("\n" + "="*70)
    print("MESURE DES PERFORMANCES")
    print("="*70)
    
    for cle in categories:
        valeurs = dataset[cle]
        print(f"Catégorie {cle} :")
        for algo in algos:
            tps = temps_moyen(algo, valeurs, timeout=timeout)
            if tps is None:
                print(f"    {algo.__name__:<15} : TIMEOUT")
                resultats[algo.__name__].append(None)
            else:
                print(f"    {algo.__name__:<15} : {tps:.6f}s")
                resultats[algo.__name__].append(tps)
    return resultats

"""def mesurer_temps_par_categorie(algo, dataset, categories=None, timeout=120):
    if categories is None:
        categories = trier_categories(dataset)
    return [temps_moyen(algo, dataset[cle], timeout=timeout) for cle in categories]"""


def afficher_courbes(algos, noms, dataset, categories=None, log_scale=False, timeout=120):
    if categories is None:
        categories = trier_categories(dataset)


    x = [int(cle.split('_')[0]) for cle in categories]


    tous_les_temps = temps_par_categorie(algos, dataset, categories, timeout=timeout)

    # Tracé des courbes
    plt.figure(figsize=(10, 6))
    
    for algo, nom in zip(algos, noms):
   
        y_brut = tous_les_temps[algo.__name__]
        

        y = [t if t is not None else float('nan') for t in y_brut] 
        
        plt.plot(x, y, marker='o', label=nom)


    plt.title("Comparaison des performances : " + ("Échelle Log" if log_scale else "Échelle Linéaire"))
    plt.xlabel("Nombre de chiffres")
    plt.ylabel("Temps moyen (secondes)")
    plt.xticks(x)
    plt.grid(True, which="both", ls="-", alpha=0.5)
    plt.legend()
    
    if log_scale:
        plt.yscale("log")

    # Sauvegarde de fichiers courbes et datasets 
    os.makedirs('courbes', exist_ok=True)
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"courbes/bench_{timestamp}.png"
    plt.savefig(filename, dpi=150)
    print(f"\nGraphique sauvegardé : {filename}")
    plt.show()




#DATASET OPTIMAUX POUR CHAQUE ALGORITHME

ds_fermat = generate_dataset(modele="optimal_fermat")
ds_naif = generate_dataset(modele="optimal_naif")
ds_rho = generate_dataset(modele="optimal_rho")

#DATASET RANDOM

ds_random = generate_dataset(modele="random")




if __name__ == "__main__":
    #temps_algo([algo_Fermat], dataset)
    #temps_algo([algo_naif,algo_Fermat,algo_rho_pollard], ds_random, timeout=10)

    try :
        afficher_courbes(
            [algo_naif, algo_Fermat, algo_rho_pollard],
            ["Naïf", "Fermat", "Pollard"],
            ds_random,
            timeout=10
        )

    except TimeoutError :

        print("Temps écoulé")
        
        
