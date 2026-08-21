"""Catalogue des jeux de nombres à factoriser.

Les générateurs vivent dans `utils.generate_dataset` ; ce module se contente de
les décrire lisiblement et de filtrer les tailles demandées.
"""
from typing import Dict, List

import benchmark  # noqa: F401  (configure sys.path)
from utils import generate_dataset


DESCRIPTIONS: Dict[str, str] = {
    "random": "Semi-premiers p*q quelconques (p nettement plus petit que q). "
              "Le cas général, à utiliser pour comparer des familles d'algos.",
    "optimal_fermat": "p et q très proches de sqrt(n). Cas favorable à Fermat.",
    "optimal_naif": "Un tout petit facteur (< 1000). Cas favorable aux divisions successives.",
    "optimal_rho": "Plus petit facteur de taille moyenne (~n^(1/4)). Cas favorable à Pollard rho.",
    "optimal_naif_avec_saut": "Ratio q/p entre 1.5 et 2.5. Cas favorable aux sauts par la pente.",
}

DEFAUT = "random"


def construire(modele: str = DEFAUT,
               repetitions: int = 10,
               chiffres_min: int = 5,
               chiffres_max: int = 19) -> Dict[str, List[int]]:
    """Génère le dataset puis ne garde que les tailles dans [chiffres_min, chiffres_max]."""
    if modele not in DESCRIPTIONS:
        raise KeyError(
            f"Dataset inconnu : '{modele}'.\n"
            f"Disponibles : {', '.join(DESCRIPTIONS)}"
        )
    complet = generate_dataset(modele=modele, repetition=repetitions)
    return {
        cle: valeurs
        for cle, valeurs in complet.items()
        if chiffres_min <= nb_chiffres(cle) <= chiffres_max
    }


def nb_chiffres(cle: str) -> int:
    """'12_chiffres' -> 12"""
    return int(str(cle).split("_")[0])


def categories_triees(dataset: Dict[str, List[int]]) -> List[str]:
    return sorted(dataset, key=nb_chiffres)
