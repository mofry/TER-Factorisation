"""Interface simple pour générer des courbes depuis la nouvelle structure.
Ce module wrappe `courbes.afficher_courbes` et fournit des helpers CLI-friendly.
"""
from courbes import afficher_courbes


def plot(algos, noms, dataset, log_scale=True, timeout=180, mode='temps', categories=None):
    return afficher_courbes(algos=algos, noms=noms, dataset=dataset, categories=categories, log_scale=log_scale, timeout=timeout, mode=mode)

__all__ = ['plot']
