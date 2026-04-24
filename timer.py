import time
from algo_naif import *
from algo_Fermat import *

def compare_algo(algo1 , algo2 , n , repetition = 10) :

    start1 = time.perf_counter()
    for i in range(repetition):
        algo1(n)
    end1 = time.perf_counter()


    
    start2 = time.perf_counter()
    for i in range(repetition):
        algo2(n)
    end2 = time.perf_counter()

    print(f"Temps algo 1 : {end1 - start1}")

    print(f"Temps algo 2 : {end2 - start2}")



#compare_algo(algo_naif,algo_naif_rec,15,10)

compare_algo(algo_naif,algo_Fermat,8989,10)






    
