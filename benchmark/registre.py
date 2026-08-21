"""Catalogue des algorithmes de factorisation disponibles.

C'est le SEUL fichier à modifier pour rendre un nouvel algorithme traçable.
Ajoute une entrée `Algo(...)` dans la liste `CATALOGUE` en bas du fichier et il
apparaîtra automatiquement dans `python3 bench.py --liste`.

Chaque entrée décrit :
  - où trouver la fonction (module + nom),
  - ce qu'elle renvoie (pour savoir la vérifier et compter les itérations),
  - ses paramètres réglables (ex. le `M` de Pollard rho),
  - le dataset sur lequel elle brille.
"""
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional
import importlib

import benchmark  # noqa: F401  (configure sys.path pour les modules d'algos)


# --- Formes de retour possibles -------------------------------------------
# Elles disent au runner comment lire ce que renvoie un algorithme.
FACTEURS = "facteurs"                      # -> [2, 3, 5]
FACTEURS_ITERATIONS = "facteurs+iterations"  # -> ([2, 3, 5], 42)
PAIRE = "paire"                            # -> (p, q)  (crible quadratique)


@dataclass(frozen=True)
class Parametre:
    """Un réglage numérique exposé en ligne de commande (`algo:M=200`)."""
    nom: str
    defaut: int
    aide: str


@dataclass(frozen=True)
class Algo:
    cle: str                     # identifiant court tapé en ligne de commande
    label: str                   # nom lisible affiché dans la légende
    module: str                  # module Python qui contient la fonction
    fonction: str                # nom de la fonction
    description: str
    famille: str = "classique"   # "classique" ou "optimisé"
    forme: str = FACTEURS
    parametres: List[Parametre] = field(default_factory=list)
    dataset_conseille: str = "random"

    # -- utilitaires --------------------------------------------------------
    @property
    def compte_iterations(self) -> bool:
        """L'algo sait-il rapporter son nombre d'itérations ?"""
        return self.forme == FACTEURS_ITERATIONS

    def defauts(self) -> Dict[str, int]:
        return {p.nom: p.defaut for p in self.parametres}

    def charger(self) -> Callable:
        """Importe la fonction. Lève ImportError/AttributeError si indisponible."""
        module = importlib.import_module(self.module)
        return getattr(module, self.fonction)

    def indisponibilite(self) -> Optional[str]:
        """Renvoie la raison pour laquelle l'algo ne peut pas tourner, sinon None."""
        try:
            self.charger()
            return None
        except Exception as erreur:  # ImportError, AttributeError, ...
            return f"{type(erreur).__name__}: {erreur}"

    def signature(self, valeurs: Dict[str, int]) -> str:
        """Label enrichi des paramètres non vides : 'Pollard rho opti (M=200)'."""
        if not valeurs:
            return self.label
        reglages = ", ".join(f"{nom}={valeur}" for nom, valeur in valeurs.items())
        return f"{self.label} ({reglages})"


# ---------------------------------------------------------------------------
# LE CATALOGUE
# ---------------------------------------------------------------------------
CATALOGUE: List[Algo] = [
    # --- Divisions successives -------------------------------------------
    Algo(
        cle="naif",
        label="Naïf",
        module="algo_naif",
        fonction="algo_naif",
        description="Divisions successives de 2 à sqrt(n). La référence de base.",
        famille="classique",
        forme=FACTEURS,
        dataset_conseille="optimal_naif",
    ),
    Algo(
        cle="naif-compte",
        label="Naïf (instrumenté)",
        module="opti_naif",
        fonction="algo_naif",
        description="Même algorithme naïf, mais qui rapporte son nombre d'itérations. "
                    "À utiliser comme référence en mode --mode iterations.",
        famille="classique",
        forme=FACTEURS_ITERATIONS,
        dataset_conseille="optimal_naif",
    ),
    Algo(
        cle="naif-pente",
        label="Naïf + pente",
        module="opti_naif",
        fonction="amelioration_avec_pente",
        description="Naïf accéléré : le quotient sert à calculer combien de "
                    "diviseurs on peut sauter d'un coup.",
        famille="optimisé",
        forme=FACTEURS_ITERATIONS,
        dataset_conseille="optimal_naif_avec_saut",
    ),
    Algo(
        cle="naif-saut-pair",
        label="Naïf + saut pair",
        module="opti_naif",
        fonction="opti_algo_naif_saut_pair",
        description="Variante de la pente qui saute en plus les parties entières paires.",
        famille="optimisé",
        forme=FACTEURS_ITERATIONS,
        dataset_conseille="optimal_naif_avec_saut",
    ),
    Algo(
        cle="interpolation",
        label="Naïf + interpolation",
        module="interpolation",
        fonction="interpolation_naif",
        description="Part de sqrt(n) et remonte : la pente entre les deux derniers "
                    "quotients sert à interpoler le prochain diviseur à tester. "
                    "Attention, renvoie le couple (p, q) et non la décomposition "
                    "complète — le nombre d'itérations reste comparable sur des "
                    "semi-premiers.",
        famille="optimisé",
        forme=FACTEURS_ITERATIONS,
        dataset_conseille="optimal_naif_avec_saut",
    ),
    Algo(
        cle="roue6",
        label="Roue base 6",
        module="opti_naif",
        fonction="roue_de_factorisation_base6",
        description="Divisions successives en sautant les multiples de 2 et 3.",
        famille="optimisé",
        forme=FACTEURS,
        dataset_conseille="optimal_naif",
    ),
    Algo(
        cle="roue30",
        label="Roue base 30",
        module="opti_naif",
        fonction="roue_de_factorisation_base30",
        description="Divisions successives en sautant les multiples de 2, 3 et 5.",
        famille="optimisé",
        forme=FACTEURS,
        dataset_conseille="optimal_naif",
    ),

    # --- Fermat ------------------------------------------------------------
    Algo(
        cle="fermat",
        label="Fermat",
        module="algo_Fermat",
        fonction="algo_Fermat",
        description="Recherche de n = a² - b². Excellent quand p et q sont proches.",
        famille="classique",
        forme=FACTEURS,
        dataset_conseille="optimal_fermat",
    ),
    Algo(
        cle="fermat-opti",
        label="Fermat optimisé",
        module="opti_Fermat",
        fonction="opti_fermat",
        description="Fermat qui ne teste que les valeurs de 'a' dont les k derniers "
                    "chiffres sont compatibles avec un carré modulo 10^k.",
        famille="optimisé",
        forme=FACTEURS_ITERATIONS,
        parametres=[
            Parametre("k", 1, "Nombre de derniers chiffres utilisés pour le filtre (1 ou 2)."),
        ],
        dataset_conseille="optimal_fermat",
    ),

    # --- Pollard rho -------------------------------------------------------
    Algo(
        cle="rho",
        label="Pollard",
        module="algo_rho_Pollard",
        fonction="algo_rho_pollard",
        description="Marche pseudo-aléatoire + pgcd. Bon sur les facteurs de taille moyenne.",
        famille="classique",
        forme=FACTEURS,
        dataset_conseille="optimal_rho",
    ),
    Algo(
        cle="rho-opti",
        label="Pollard optimisé",
        module="opti_rho_polard",
        fonction="opti_rho_pollard",
        description="Pollard rho avec accumulation des produits : un seul pgcd "
                    "toutes les M itérations.",
        famille="optimisé",
        forme=FACTEURS,
        parametres=[
            Parametre("M", 100, "Nombre d'itérations entre deux calculs de pgcd."),
        ],
        dataset_conseille="optimal_rho",
    ),

    # --- Crible quadratique ------------------------------------------------
    Algo(
        cle="crible",
        label="Crible Quadratique",
        module="algo_crible_classique",
        fonction="algo_crible_quadratic",
        description="Crible quadratique, noyau de matrice par pivot de Gauss classique.",
        famille="classique",
        forme=PAIRE,
        parametres=[
            Parametre("borne_B", 1000, "Borne de friabilité de la base de facteurs."),
            Parametre("taille_intervalle", 5000, "Largeur d'un bloc de criblage."),
        ],
        dataset_conseille="random",
    ),
    Algo(
        cle="crible-opti",
        label="Crible Quadratique optimisé",
        module="opti_crible",
        fonction="algo_crible_quadratic_optimise",
        description="Même crible, mais l'algèbre linéaire se fait sur des entiers "
                    "utilisés comme masques de bits.",
        famille="optimisé",
        forme=PAIRE,
        parametres=[
            Parametre("borne_B", 1000, "Borne de friabilité de la base de facteurs."),
            Parametre("taille_intervalle", 5000, "Largeur d'un bloc de criblage."),
        ],
        dataset_conseille="random",
    ),
]


PAR_CLE: Dict[str, Algo] = {algo.cle: algo for algo in CATALOGUE}


def get(cle: str) -> Algo:
    """Récupère un algo par sa clé, avec un message d'erreur utile si inconnue."""
    if cle not in PAR_CLE:
        proches = [k for k in PAR_CLE if cle in k or k in cle]
        piste = f" Vouliez-vous dire : {', '.join(proches)} ?" if proches else ""
        raise KeyError(
            f"Algorithme inconnu : '{cle}'.{piste}\n"
            f"Liste complète : python3 bench.py --liste"
        )
    return PAR_CLE[cle]


def cles() -> List[str]:
    return [algo.cle for algo in CATALOGUE]
