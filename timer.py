import time
from algo_naif import *
from algo_Fermat import *
from algo_rho_Pollard import *

def temps_algo(algo1 , algo2 , algo3 ,  dataset , cle = "8_chiffres") :


    start1,start2,start3,end1,end2, end3 = 0,0,0,0,0,0

    start1 = time.perf_counter()
    for i in dataset[cle] :
        algo1(i)
    end1 = time.perf_counter()
    tps_moyen1 = (end1-start1)/10


    

    start2 = time.perf_counter()
    for i in dataset[cle] :
        algo2(i)
    end2 = time.perf_counter()
    tps_moyen2 = (end2-start3)/10



    start3 = time.perf_counter()
    for i in dataset[cle] :
        algo3(i)
    end3 = time.perf_counter()
    tps_moyen3 = (end3-start3)/10



    print(f" Algo naïf : {tps_moyen1}")
    print(f" Algo de Fermat : {tps_moyen2}")
    print(f" Algo rho de Pollard : {tps_moyen3}")






#Construction du dataset 
"""
Je vais dans un premier temps faire un dataset avec 
des nombres semi premiers qui vont de 5 à 10 chiffres maximum

"""


dataset = {
    "5_chiffres": [10403, 24067, 41117, 50653, 64219, 70607, 85639, 91523, 98929, 99991],
    "6_chiffres": [100907, 251509, 401321, 521443, 607217, 735161, 804529, 882067, 954121, 998857],
    "7_chiffres": [1005221, 2244221, 3501221, 4811561, 5714341, 6902261, 7401101, 8254421, 9112213, 9997729],
    "8_chiffres": [10022329, 25055021, 42100801, 55104037, 68085031, 72051211, 84022441, 89100121, 94110301, 99981601],
    "9_chiffres": [100028009, 250015001, 400032007, 520014023, 600072017, 730051013, 800045029, 880020067, 950041021, 999988001],
    "10_chiffres": [1000030001, 2500055001, 4000077001, 5200014003, 6000072017, 7300051001, 8000045029, 8800020067, 9500041021, 9999982001]
}




temps_algo(algo_naif,algo_Fermat,algo_rho_pollard,dataset)
















    
