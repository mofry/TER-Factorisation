import time
import sys
import os
import signal
import json
import datetime

# matplotlib may not be available in the execution environment (PEP 668).
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except Exception:
    MATPLOTLIB_AVAILABLE = False


sys.setrecursionlimit(10000)  # Augmenter la limite de récursion pour les grands nombres


from algos_classiques.algo_naif import *
from algos_classiques.algo_Fermat import *
from algos_classiques.algo_rho_Pollard import *
from algo_crible_algebrique import algo_crible_quadratic


from utils import *






def handler(signum , frame) :
    raise TimeoutError("Temps limite d'execution atteint")


def est_carre(dataset , cle) : 
    cmp = 0
    for i in dataset[cle] :
        if sqrt(i).is_integer():

            cmp+=1
    return cmp





def completer_resultats_avec_none(resultats, taille):
    for valeurs in resultats.values():
        while len(valeurs) < taille:
            valeurs.append(None)
    return resultats


def temps_moyen(algo, valeurs, timeout=120):
    if not valeurs:
        return 0.0

    signal.signal(signal.SIGALRM, handler)
    signal.setitimer(signal.ITIMER_REAL, timeout)
    try:
        start = time.perf_counter()
        for valeur in valeurs:
            algo(valeur)
        end = time.perf_counter()
        return (end - start) / len(valeurs)
    except TimeoutError:
        print(f"    {algo.__name__} sur cette catégorie a dépassé {timeout}s")
        return None
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


def trier_categories(dataset):
    """Trie les catégories par nombre de chiffres (croissant)"""
    return sorted(dataset.keys(), key=lambda cle: int(cle.split('_')[0]))
# la fonction trie les clés du dataset dans l'ordre croissant 
# .split('_') permet de construire une liste en à partir des éléments séparés pas le '_'


def _categorie_digits(cle):
    try:
        return int(str(cle).split('_')[0])
    except (ValueError, IndexError):
        return 0


def temps_par_categorie(algos, dataset, categories=None, timeout=120):
    if categories is None:
        categories = trier_categories(dataset)

    # On crée une structure pour stocker les résultats par algo
    # { "algo_naif": [tps_cat1, tps_cat2, ...], "algo_Fermat": [...] }
    resultats = {algo.__name__: [] for algo in algos}

    print("\n" + "="*70)
    print("MESURE DES PERFORMANCES")
    print("="*70)

    disabled_algos = set()

    for cle in categories:
        digits = _categorie_digits(cle)
        valeurs = dataset[cle]
        print(f"Catégorie {cle} :")
        for algo in algos:
            if algo.__name__ in disabled_algos:
                print(f"    {algo.__name__:<15} : SKIPPED (timeout on >=10 digits)")
                resultats[algo.__name__].append(None)
                continue

            try:
                tps = temps_moyen(algo, valeurs, timeout=timeout)
            except KeyboardInterrupt:
                print("\n[!] Interruption reçue par Ctrl+C : affichage du graphique partiel.")
                return completer_resultats_avec_none(resultats, len(categories))

            if tps is None:
                print(f"    {algo.__name__:<15} : TIMEOUT")
                resultats[algo.__name__].append(None)
                # On n'arrête l'algo que pour les catégories de 10 chiffres et plus.
                if digits >= 10:
                    disabled_algos.add(algo.__name__)
            else:
                print(f"    {algo.__name__:<15} : {tps:.6f}s")
                resultats[algo.__name__].append(tps)
    return resultats




import concurrent.futures

def iterations_par_categorie(algos, dataset, categories=None, timeout=120):
    """
    Exécute les algorithmes sur le dataset et calcule le nombre moyen d'itérations.
    Attend que les algos retournent un tuple : (diviseurs, iterations)
    """
    if categories is None:
        # On suppose que tu as une fonction pour trier (ex: 30_chiffres, 32_chiffres...)
        categories = list(dataset.keys())

    # Initialisation du dictionnaire de résultats
    resultats_iterations = {algo.__name__: [] for algo in algos}

    for algo in algos:
        print(f"\n--- Comptage des itérations pour : {algo.__name__} ---")
        disabled = False

        for categorie in categories:
            digits = _categorie_digits(categorie)

            if disabled and digits >= 10:
                resultats_iterations[algo.__name__].append(None)
                print(f"  Catégorie {categorie} : SKIPPED (timeout on >=10 digits)")
                continue

            nombres = dataset[categorie]
            total_iterations = 0
            succes_count = 0
            timeout_atteint = False

            try:
                for n in nombres:
                    # Utilisation d'un ThreadPoolExecutor pour gérer le Timeout
                    try:
                        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                            future = executor.submit(algo, n)

                            # C'est ici qu'on attend la réponse : (diviseurs, iterations)
                            resultat, iterations = future.result(timeout=timeout)

                            total_iterations += iterations
                            succes_count += 1

                    except concurrent.futures.TimeoutError:
                        print(f"  [!] {algo.__name__} a dépassé le temps limite ({timeout}s) sur la catégorie {categorie}.")
                        timeout_atteint = True
                        if digits >= 10:
                            disabled = True
                        break
                    except Exception as e:
                        print(f"  [!] Erreur avec {algo.__name__} sur n={n} : {e}")
                        timeout_atteint = True
                        if digits >= 10:
                            disabled = True
                        break
            except KeyboardInterrupt:
                print(f"\n[!] Interruption reçue par Ctrl+C pour {algo.__name__} sur la catégorie {categorie} : affichage du graphique partiel.")
                return completer_resultats_avec_none(resultats_iterations, len(categories))

            if not timeout_atteint and succes_count > 0:
                moyenne = total_iterations / succes_count
                resultats_iterations[algo.__name__].append(moyenne)
                print(f"  Catégorie {categorie} : {moyenne:.0f} itérations en moyenne.")
            else:
                resultats_iterations[algo.__name__].append(None)

    return resultats_iterations

"""def mesurer_temps_par_categorie(algo, dataset, categories=None, timeout=120):
    if categories is None:
        categories = trier_categories(dataset)
    return [temps_moyen(algo, dataset[cle], timeout=timeout) for cle in categories]"""


"""def afficher_courbes(algos, noms, dataset, categories=None, log_scale=False, timeout=120):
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

"""




def afficher_courbes(algos, noms, dataset, categories=None, log_scale=False, timeout=120, mode="temps"):
    """
    Affiche les courbes de performance des algorithmes.
    :param mode: "temps" pour le chronométrage, "iterations" pour le nombre de divisions.
    """
    if categories is None:
        categories = trier_categories(dataset)

    x = [int(cle.split('_')[0]) for cle in categories]

    # Sélection de la source de données et des labels selon le mode
    try:
        if mode == "temps":
            toutes_les_donnees = temps_par_categorie(algos, dataset, categories, timeout=timeout)
            label_y = "Temps moyen (secondes)"
            titre = "Comparaison des performances en Temps : "
        elif mode == "iterations":
            toutes_les_donnees = iterations_par_categorie(algos, dataset, categories, timeout=timeout)
            label_y = "Nombre moyen d'itérations (divisions)"
            titre = "Comparaison de la complexité en Itérations : "
        else:
            raise ValueError("Le paramètre 'mode' doit être 'temps' ou 'iterations'.")
    except KeyboardInterrupt:
        print("\n[!] Interruption reçue par Ctrl+C : génération du graphique partiel.")
        toutes_les_donnees = {algo.__name__: [None] * len(categories) for algo in algos}
        label_y = "Temps moyen (secondes)" if mode == "temps" else "Nombre moyen d'itérations (divisions)"
        titre = "Comparaison des performances en Temps : " if mode == "temps" else "Comparaison de la complexité en Itérations : "

    # Tracé des courbes (ou fallback CSV si matplotlib absent)
    os.makedirs('courbes', exist_ok=True)
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')

    if MATPLOTLIB_AVAILABLE:
        plt.figure(figsize=(10, 6))
        for algo, nom in zip(algos, noms):
            y_brut = toutes_les_donnees[algo.__name__]
            # Nettoyage des valeurs None pour éviter les plantages
            y = [val if val is not None else float('nan') for val in y_brut] 
            plt.plot(x, y, marker='o', label=nom)

        plt.title(titre + ("Échelle Log" if log_scale else "Échelle Linéaire"))
        plt.xlabel("Nombre de chiffres")
        plt.ylabel(label_y)
        plt.xticks(x)
        plt.grid(True, which="both", ls="-", alpha=0.5)
        plt.legend()
        if log_scale:
            plt.yscale("log")

        # Sauvegarde image
        filename = f"courbes/bench_{mode}_{timestamp}.png"
        plt.savefig(filename, dpi=150)
        print(f"\nGraphique {mode} sauvegardé : {filename}")
        plt.show()
    else:
        # Sauvegarde CSV avec colonnes : algo;digit1;digit2;...
        csv_file = f"courbes/bench_{mode}_{timestamp}.csv"
        with open(csv_file, 'w') as f:
            header = ['algo'] + [str(d) for d in x]
            f.write(';'.join(header) + '\n')
            for algo, nom in zip(algos, noms):
                y_brut = toutes_les_donnees[algo.__name__]
                row = [nom] + [str(val) if val is not None else '' for val in y_brut]
                f.write(';'.join(row) + '\n')
        print(f"matplotlib non disponible — résultats sauvegardés: {csv_file}")


#DATASET OPTIMAUX POUR CHAQUE ALGORITHME

ds_fermat = generate_dataset(modele="optimal_fermat")
ds_naif = generate_dataset(modele="optimal_naif")
ds_rho = generate_dataset(modele="optimal_rho")

#DATASET RANDOM

ds_random = generate_dataset(modele="random")


"""

if __name__ == "__main__":
    #temps_algo([algo_Fermat], dataset)
    #temps_algo([algo_naif,algo_Fermat,algo_rho_pollard], ds_random, timeout=10)

    try :
        afficher_courbes(
            [algo_naif, algo_rho_pollard,algo_crible_quadratic],
            ["Naïf", "Pollard","Crible Quadratique"],
            ds_random,
            timeout=120
        )
    except TimeoutError :

        print("Temps écoulé")
"""      
        

"""
    try :
        afficher_courbes(
            [algo_crible_quadratic],
            ["Crible Quadratique"],
            ds_random,
            timeout=50
        )
"""

