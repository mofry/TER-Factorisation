#!/usr/bin/env python3
"""Trace les courbes de performance des algorithmes de factorisation.

DÉMARRAGE RAPIDE
    python3 bench.py --liste                 # quels algorithmes existent ?
    python3 bench.py naif fermat rho         # comparer trois algorithmes
    python3 bench.py fermat fermat-opti --dataset optimal_fermat --log

Chaque exécution produit un PNG et un CSV dans le dossier `courbes/`.
"""
import argparse
import sys
import textwrap
from typing import Dict, List, Tuple

from benchmark import datasets, registre, runner, tracer


EXEMPLES = """\
exemples
  python3 bench.py --liste
      Affiche tous les algorithmes disponibles et leur état.

  python3 bench.py naif fermat rho
      Compare les trois algorithmes classiques sur des semi-premiers quelconques.

  python3 bench.py fermat fermat-opti --dataset optimal_fermat --log
      Compare Fermat et sa version optimisée sur leur cas favorable, en échelle log.

  python3 bench.py rho-opti:M=50,200,1000 --dataset optimal_rho
      Une courbe par valeur de M : c'est un balayage de paramètre.

  python3 bench.py naif-compte naif-pente --mode iterations
      Compte les itérations au lieu du temps (algorithmes instrumentés seulement).

  python3 bench.py naif fermat --chiffres 5 12 --repetitions 20 --timeout 30
      Restreint aux nombres de 5 à 12 chiffres, 20 tirages par taille, 30s max.
"""


# ---------------------------------------------------------------------------
# Analyse de la syntaxe "algo:param=valeur[,valeur...]"
# ---------------------------------------------------------------------------
def analyser_selection(expression: str) -> List[Tuple[str, Dict[str, int]]]:
    """'rho-opti:M=50,200' -> [('rho-opti', {'M': 50}), ('rho-opti', {'M': 200})]

    Un balayage (plusieurs valeurs) n'est autorisé que sur un seul paramètre à
    la fois : c'est ce qui permet de lire le graphique.
    """
    cle, _, reste = expression.partition(":")
    cle = cle.strip()
    if not reste:
        return [(cle, {})]

    fixes: Dict[str, int] = {}
    balaye: Tuple[str, List[int]] = ("", [])

    for morceau in reste.split(";"):
        morceau = morceau.strip()
        if not morceau:
            continue
        if "=" not in morceau:
            raise ValueError(
                f"Réglage mal écrit dans '{expression}' : '{morceau}'.\n"
                f"Attendu : algo:param=valeur   (ex. rho-opti:M=200)"
            )
        nom, _, brut = morceau.partition("=")
        nom = nom.strip()
        try:
            valeurs = [int(v) for v in brut.split(",") if v.strip()]
        except ValueError:
            raise ValueError(
                f"Valeur non entière pour '{nom}' dans '{expression}' : '{brut}'."
            ) from None
        if not valeurs:
            raise ValueError(f"Aucune valeur donnée pour '{nom}' dans '{expression}'.")
        if len(valeurs) == 1:
            fixes[nom] = valeurs[0]
        elif balaye[1]:
            raise ValueError(
                f"'{expression}' balaye deux paramètres à la fois "
                f"('{balaye[0]}' et '{nom}'). Fais un seul balayage par appel."
            )
        else:
            balaye = (nom, valeurs)

    if not balaye[1]:
        return [(cle, fixes)]
    nom, valeurs = balaye
    return [(cle, {**fixes, nom: valeur}) for valeur in valeurs]


# ---------------------------------------------------------------------------
# Affichages d'aide
# ---------------------------------------------------------------------------
def afficher_catalogue() -> None:
    print("\nALGORITHMES DISPONIBLES")
    print("=" * 78)

    for famille in ("classique", "optimisé"):
        membres = [a for a in registre.CATALOGUE if a.famille == famille]
        if not membres:
            continue
        print(f"\n  {famille.upper()}")
        for algo in membres:
            raison = algo.indisponibilite()
            etat = "" if raison is None else "  [INDISPONIBLE]"
            print(f"\n    {algo.cle:<16}{algo.label}{etat}")
            for ligne in textwrap.wrap(algo.description, 68):
                print(f"    {'':<16}{ligne}")
            if algo.parametres:
                for parametre in algo.parametres:
                    print(f"    {'':<16}· {parametre.nom} (défaut {parametre.defaut}) "
                          f"— {parametre.aide}")
            if algo.compte_iterations:
                print(f"    {'':<16}· compatible --mode iterations")
            print(f"    {'':<16}· jeu de test conseillé : {algo.dataset_conseille}")
            if raison:
                print(f"    {'':<16}· cause : {raison}")

    print("\n\nJEUX DE TEST (--dataset)")
    print("=" * 78)
    for nom, description in datasets.DESCRIPTIONS.items():
        marque = "  (défaut)" if nom == datasets.DEFAUT else ""
        print(f"\n    {nom}{marque}")
        for ligne in textwrap.wrap(description, 68):
            print(f"    {'':<4}{ligne}")

    print("\n\nExemple :  python3 bench.py naif fermat rho --dataset random\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def construire_parseur() -> argparse.ArgumentParser:
    parseur = argparse.ArgumentParser(
        prog="bench.py",
        description=__doc__,
        epilog=EXEMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parseur.add_argument(
        "algos", nargs="*", metavar="ALGO",
        help="Clés des algorithmes à tracer (voir --liste). "
             "Syntaxe des réglages : algo:param=valeur, ou algo:param=v1,v2 pour un balayage.",
    )
    parseur.add_argument("--liste", "-l", action="store_true",
                         help="Affiche les algorithmes et jeux de test disponibles, puis quitte.")
    parseur.add_argument("--dataset", "-d", default=datasets.DEFAUT,
                         choices=sorted(datasets.DESCRIPTIONS),
                         help=f"Jeu de nombres à factoriser (défaut : {datasets.DEFAUT}).")
    parseur.add_argument("--mode", "-m", default=runner.TEMPS,
                         choices=[runner.TEMPS, runner.ITERATIONS],
                         help="Ce qu'on mesure (défaut : temps).")
    parseur.add_argument("--chiffres", "-c", nargs=2, type=int, metavar=("MIN", "MAX"),
                         default=[5, 15],
                         help="Plage de tailles de nombres testées (défaut : 5 15, max 19).")
    parseur.add_argument("--repetitions", "-r", type=int, default=10,
                         help="Nombre de tirages par taille (défaut : 10).")
    parseur.add_argument("--timeout", "-t", type=float, default=60.0,
                         help="Temps max par algo et par taille, en secondes (défaut : 60).")
    parseur.add_argument("--log", action="store_true",
                         help="Échelle logarithmique en ordonnée (recommandé pour comparer "
                              "des algos d'ordres de grandeur différents).")
    parseur.add_argument("--titre", help="Titre personnalisé du graphique.")
    parseur.add_argument("--sortie", "-o", metavar="FICHIER",
                         help="Chemin du PNG produit (le CSV prend le même nom). "
                              "Par défaut : courbes/bench_<mode>_<dataset>_<date>.png")
    parseur.add_argument("--pas-afficher", action="store_true",
                         help="Enregistre les fichiers sans ouvrir de fenêtre.")
    parseur.add_argument("--silencieux", "-q", action="store_true",
                         help="N'affiche pas les mesures au fil de l'eau.")
    return parseur


def main(argv=None) -> int:
    parseur = construire_parseur()
    args = parseur.parse_args(argv)

    if args.liste:
        afficher_catalogue()
        return 0

    if not args.algos:
        parseur.print_help()
        print("\n[!] Aucun algorithme demandé. "
              "Commence par :  python3 bench.py --liste")
        return 1

    chiffres_min, chiffres_max = args.chiffres
    if chiffres_min > chiffres_max:
        print("[!] --chiffres MIN doit être inférieur ou égal à MAX.")
        return 1

    # 1. Résolution des algorithmes demandés
    try:
        selections = [s for expression in args.algos
                      for s in analyser_selection(expression)]
        courbes = [runner.preparer(cle, reglages) for cle, reglages in selections]
    except (KeyError, ValueError) as erreur:
        print(f"[!] {erreur}")
        return 1
    except ImportError as erreur:
        print(f"[!] Impossible de charger un algorithme : {erreur}")
        print("    Vérifie l'état des algos avec :  python3 bench.py --liste")
        return 1

    # 2. Génération du jeu de test
    if not args.silencieux:
        print(f"Jeu de test « {args.dataset} » : {args.repetitions} nombres par taille, "
              f"de {chiffres_min} à {chiffres_max} chiffres.")
        print("Génération des nombres...")
    dataset = datasets.construire(
        modele=args.dataset,
        repetitions=args.repetitions,
        chiffres_min=chiffres_min,
        chiffres_max=chiffres_max,
    )
    if not dataset:
        print(f"[!] Aucun nombre généré pour la plage {chiffres_min}-{chiffres_max}. "
              f"Le générateur couvre 5 à 19 chiffres.")
        return 1

    # 3. Mesure
    try:
        categories = runner.mesurer(
            courbes, dataset,
            mode=args.mode,
            timeout=args.timeout,
            bavard=not args.silencieux,
        )
    except KeyboardInterrupt:
        print("\n[!] Interrompu — tracé des mesures déjà obtenues.")
        categories = datasets.categories_triees(dataset)
        for courbe in courbes:
            courbe.valeurs += [None] * (len(categories) - len(courbe.valeurs))

    # 4. Tracé
    tracer.tracer(
        courbes, categories,
        mode=args.mode,
        dataset_nom=args.dataset,
        log=args.log,
        titre=args.titre,
        sortie=args.sortie,
        afficher=not args.pas_afficher,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
