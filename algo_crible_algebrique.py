"""Compatibility wrapper for quadratic sieve modules.
This file re-exports the split implementations so existing imports keep working.
"""
from algo_crible_core import (
    sieve_primes, tonelli_shanks, racines_modulo,
    generer_base_facteurs, phase_de_criblage, construire_matrice, calculer_facteurs_finaux
)
from algos_classiques.algo_crible_classique import algo_crible_quadratic, trouver_noyau_matrice
from optimisations.opti_crible import (
    algo_crible_quadratic_optimise, construire_matrice_binaire, trouver_noyau_matrice_optimise
)

__all__ = [
    'sieve_primes', 'tonelli_shanks', 'racines_modulo',
    'generer_base_facteurs', 'phase_de_criblage', 'construire_matrice', 'calculer_facteurs_finaux',
    'algo_crible_quadratic', 'algo_crible_quadratic_optimise',
    'construire_matrice_binaire', 'trouver_noyau_matrice', 'trouver_noyau_matrice_optimise'
]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Crible quadratique : version classique ou optimisée")
    parser.add_argument("n", type=int, help="Nombre à factoriser")
    parser.add_argument("--mode", choices=["classique", "optimise"], default="classique", help="Choisir la version du crible")
    parser.add_argument("--borne", type=int, default=1000, help="Borne B pour la base friable")
    parser.add_argument("--interval", type=int, default=5000, help="Taille de l'intervalle de criblage")
    args = parser.parse_args()

    if args.mode == "optimise":
        result = algo_crible_quadratic_optimise(args.n, borne_B=args.borne, taille_intervalle=args.interval)
    else:
        result = algo_crible_quadratic(args.n, borne_B=args.borne, taille_intervalle=args.interval)

    print(f"Mode : {args.mode}")
    print(f"Résultat : {result}")
