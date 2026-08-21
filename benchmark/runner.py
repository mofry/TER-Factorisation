"""Exécution mesurée des algorithmes sur un dataset.

Deux modes :
  - "temps"      : temps moyen par nombre, pour chaque taille de nombre ;
  - "iterations" : nombre moyen d'itérations (seuls les algos instrumentés
                   savent le rapporter, cf. `forme` dans le registre).

Un algorithme qui dépasse le timeout sur une taille est désactivé pour toutes
les tailles supérieures : inutile d'attendre, il ne redeviendra pas plus rapide.
"""
import signal
import time
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

from benchmark import datasets, registre

TEMPS = "temps"
ITERATIONS = "iterations"


class Depassement(Exception):
    """Le timeout imparti a été atteint."""


def _sonnerie(signum, frame):
    raise Depassement()


class _Chrono:
    """Interrompt le bloc `with` au bout de `secondes` (Unix, thread principal)."""

    def __init__(self, secondes: float):
        self.secondes = secondes

    def __enter__(self):
        self._precedent = signal.signal(signal.SIGALRM, _sonnerie)
        signal.setitimer(signal.ITIMER_REAL, self.secondes)
        return self

    def __exit__(self, *exc):
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, self._precedent)
        return False


@dataclass
class Courbe:
    """Une courbe à tracer : un algorithme, ses réglages, ses mesures."""
    cle: str
    label: str
    algo: registre.Algo
    reglages: Dict[str, int]
    appel: Callable
    valeurs: List[Optional[float]] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)

    @property
    def a_des_mesures(self) -> bool:
        return any(v is not None for v in self.valeurs)


def preparer(cle: str, reglages: Dict[str, int]) -> Courbe:
    """Construit une Courbe prête à mesurer à partir d'une clé du registre."""
    algo = registre.get(cle)
    inconnus = set(reglages) - set(algo.defauts())
    if inconnus:
        attendus = ", ".join(algo.defauts()) or "aucun"
        raise KeyError(
            f"Paramètre(s) inconnu(s) pour '{cle}' : {', '.join(sorted(inconnus))}. "
            f"Paramètres acceptés : {attendus}."
        )

    fonction = algo.charger()
    effectifs = {**algo.defauts(), **reglages}

    if effectifs:
        def appel(n, _f=fonction, _kw=effectifs):
            return _f(n, **_kw)
    else:
        appel = fonction

    # On n'affiche dans la légende que les réglages explicitement demandés,
    # pour ne pas alourdir les cas par défaut.
    return Courbe(
        cle=cle,
        label=algo.signature(reglages),
        algo=algo,
        reglages=effectifs,
        appel=appel,
    )


def _iterations_du_resultat(resultat) -> Optional[int]:
    """Extrait le compteur d'itérations d'un retour (facteurs, iterations)."""
    if isinstance(resultat, tuple) and len(resultat) == 2 and isinstance(resultat[1], int):
        return resultat[1]
    return None


def mesurer(courbes: List[Courbe],
            dataset: Dict[str, List[int]],
            mode: str = TEMPS,
            timeout: float = 60.0,
            bavard: bool = True) -> List[str]:
    """Remplit `courbe.valeurs` pour chaque catégorie. Renvoie les catégories triées."""
    categories = datasets.categories_triees(dataset)

    if mode == ITERATIONS:
        muettes = [c for c in courbes if not c.algo.compte_iterations]
        for courbe in muettes:
            courbe.notes.append("ne rapporte pas ses itérations")
        if bavard and muettes:
            noms = ", ".join(c.cle for c in muettes)
            print(f"[!] Ignorés en mode iterations (non instrumentés) : {noms}")
            print("    Astuce : utilise --mode temps, ou les clés instrumentées "
                  "(naif-compte, naif-pente, naif-saut-pair, fermat-opti).")
        courbes = [c for c in courbes if c.algo.compte_iterations]

    # cle -> raison de l'abandon (timeout ou erreur sur une taille précédente)
    abandonnes: Dict[str, str] = {}

    for categorie in categories:
        nombres = dataset[categorie]
        if bavard:
            print(f"\n{categorie} ({len(nombres)} nombres)")

        for courbe in courbes:
            if courbe.cle in abandonnes:
                courbe.valeurs.append(None)
                if bavard:
                    print(f"  {courbe.label:<42} abandonné ({abandonnes[courbe.cle]})")
                continue

            mesure, incident = _mesurer_categorie(courbe, nombres, mode, timeout)
            courbe.valeurs.append(mesure)

            if incident:
                abandonnes[courbe.cle] = incident.split(" (")[0].split(":")[0]
                courbe.notes.append(f"{incident} à partir de {categorie}")
                if bavard:
                    print(f"  {courbe.label:<42} {incident}")
            elif bavard:
                unite = "s" if mode == TEMPS else " itérations"
                rendu = f"{mesure:.6f}{unite}" if mode == TEMPS else f"{mesure:,.0f}{unite}"
                print(f"  {courbe.label:<42} {rendu}")

    return categories


def _mesurer_categorie(courbe: Courbe,
                       nombres: List[int],
                       mode: str,
                       timeout: float):
    """Renvoie (mesure_moyenne | None, message_d_incident | None)."""
    if not nombres:
        return None, None

    total = 0.0
    reussites = 0

    try:
        with _Chrono(timeout):
            for n in nombres:
                if mode == TEMPS:
                    debut = time.perf_counter()
                    courbe.appel(n)
                    total += time.perf_counter() - debut
                else:
                    resultat = courbe.appel(n)
                    iters = _iterations_du_resultat(resultat)
                    if iters is None:
                        return None, "retour inattendu (pas de compteur d'itérations)"
                    total += iters
                reussites += 1
    except Depassement:
        return None, f"TIMEOUT (> {timeout:g}s)"
    except RecursionError:
        return None, "RecursionError (profondeur de récursion dépassée)"
    except Exception as erreur:
        return None, f"ERREUR {type(erreur).__name__}: {erreur}"

    return total / reussites, None
