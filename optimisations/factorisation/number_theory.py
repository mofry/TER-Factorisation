"""Rassemble les helpers de théorie des nombres réutilisables.
Ce module wrappe les implémentations existantes pour éviter les imports circulaires
et fournir une API centralisée.
"""
from math import gcd, isqrt

# Certaines fonctions sont déjà définies dans les modules existants ; on les ré-exporte.
from algo_crible_algebrique import tonelli_shanks, racines_modulo
from utils import is_prime

__all__ = ['gcd', 'isqrt', 'tonelli_shanks', 'racines_modulo', 'is_prime']
