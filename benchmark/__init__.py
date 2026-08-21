"""Outillage de benchmark et de tracé de courbes pour le projet TER-Factorisation.

Point d'entrée conseillé : le script `bench.py` à la racine du dépôt.

    python3 bench.py --liste
    python3 bench.py naif fermat rho

Ce module se charge aussi de rendre les modules d'algorithmes importables : les
fichiers historiques (`algos_classiques/*.py`, `optimisations/*.py`) s'importent
entre eux par leur nom court (`from utils import ...`), donc on ajoute leurs
dossiers au `sys.path`.
"""
import os
import sys

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))

# Ordre important : la racine d'abord (pour `utils`, `algo_crible_core`, ...)
_DOSSIERS_ALGOS = [
    RACINE,
    os.path.join(RACINE, "algos_classiques"),
    os.path.join(RACINE, "optimisations"),
]

for _dossier in _DOSSIERS_ALGOS:
    if os.path.isdir(_dossier) and _dossier not in sys.path:
        sys.path.insert(0, _dossier)

__all__ = ["RACINE"]
