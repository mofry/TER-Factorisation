import pandas as pd
from math import ceil , floor

from utils import generate_dataset
from utils import is_prime
# ici je veux générer un dataset de nombres de 5 à 10 chiffres pour commencer pour lesquels je ais analyser leurs parties 
#entiere ou decimale


"""

dataset = generate_dataset("random")
df = pd.DataFrame(dataset)

print (df["5_chiffres"])

for cle in dataset.keys():

    for i in df[cle]:
        for k in range(n/2):
            if(is_prime(k) == True):
                print(i/k)
                k+=1



test = pd.DataFrame({'5_chiffres' : [63977,23073,32096]})

for number in test :

    for k in range(2,number/2):

        test.append



test.to_csv("./opti_naif.csv" , sep = ';')


"""


# 1. Génération ou définition du dataset
# test = pd.DataFrame(generate_dataset("random")) # Pour utiliser votre fonction
test = pd.DataFrame({'nombres': [100, 73, 326]})

resultats = []
resultats_quotient = []
# 2. On parcourt chaque colonne du DataFrame
for col in test.columns:
    # On parcourt chaque nombre de la colonne
    
    for number in test[col]:
        if is_prime(number) == True:
            break
        # On cherche k de 2 à n/2 (on convertit en int car range n'accepte que des entiers)
        limit = int(number / 2) + 1
        for k in range(2, limit):
        
                # On enregistre chaque division dans notre liste
            resultats.append({
                    'Colonne_Origine': col,
                    'Nombre_N': number,
                    'Nombre_K': k,
                    'Quotient_N_K': number / k,
                    'Est_Entier': (number % k == 0)
            })
        j = 2
        while j < limit:

            if abs(j - number / 2) <= 10:
                q = floor(number / j)
                next_j = floor(number / q) + 1
                if(next_j > limit) :
                    next_j = limit
                resultats_quotient.append({
                    'Colonne_Origine': col,
                    'Nombre_N': number,
                    'Nombre_K': j,
                    'Quotient_N_K': number / j,
                    'Est_Entier': (number % j == 0)
                })
                j = next_j
            else:
                resultats_quotient.append({
                    'Colonne_Origine': col,
                    'Nombre_N': number,
                    'Nombre_K': j,
                    'Quotient_N_K': number / j,
                    'Est_Entier': (number % j == 0)
                })
                j += 1

# 3. On crée le DataFrame final à partir de la liste de résultats
df_final = pd.DataFrame(resultats)
df_final_quotient = pd.DataFrame(resultats_quotient)

# 4. Exportation avec le séparateur ';' pour Excel FR
df_final.to_csv("./opti_naif.csv", sep=';', index=False, decimal=',')
df_final_quotient.to_csv("./opti_naif_methode_quotient.csv", sep=';', index=False, decimal=',')
print("Analyse terminée. Fichiers 'opti_naif.csv' et 'opti_naif_methode_quotient.csv' générés.")