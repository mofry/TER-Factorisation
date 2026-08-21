"""Tracé des courbes de performance.

Le rendu reprend exactement le style matplotlib d'origine du projet
(`afficher_courbes`) : couleurs par défaut, marqueurs ronds, grille légère,
figure 10x6.

Le graphique est accompagné d'un CSV du même nom : les valeurs restent lisibles
même quand deux courbes se superposent ou qu'on imprime en noir et blanc.
"""
import csv
import datetime
import os
from typing import Dict, List, Optional

from benchmark import datasets
from benchmark.runner import ITERATIONS, TEMPS, Courbe

DOSSIER_SORTIE = "courbes"


def tracer(courbes: List[Courbe],
           categories: List[str],
           mode: str = TEMPS,
           dataset_nom: str = "random",
           log: bool = False,
           titre: Optional[str] = None,
           sortie: Optional[str] = None,
           afficher: bool = True) -> Dict[str, Optional[str]]:
    """Trace les courbes et enregistre PNG + CSV. Renvoie les chemins produits."""
    tracables = [c for c in courbes if c.a_des_mesures]
    x = [datasets.nb_chiffres(c) for c in categories]

    base = _chemin_de_base(sortie, mode, dataset_nom)
    chemin_csv = base + ".csv"
    _ecrire_csv(chemin_csv, courbes, x, mode)

    if not tracables:
        print("\n[!] Aucune mesure exploitable — rien à tracer.")
        _resumer_notes(courbes)
        print(f"Détail des mesures : {chemin_csv}")
        return {"png": None, "csv": chemin_csv}

    try:
        import matplotlib
        if not afficher:
            matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n[!] matplotlib n'est pas installé : seul le CSV a été produit.")
        print("    Installe-le avec :  pip install -r requirements.txt")
        return {"png": None, "csv": chemin_csv}

    plt.figure(figsize=(10, 6))

    for courbe in tracables:
        y = [v if v is not None else float("nan") for v in courbe.valeurs]
        plt.plot(x, y, marker='o', label=courbe.label)

    plt.title(titre or _titre(mode, log))
    plt.xlabel("Nombre de chiffres")
    plt.ylabel(_label_y(mode))
    plt.xticks(x)
    plt.grid(True, which="both", ls="-", alpha=0.5)
    plt.legend()

    if log:
        plt.yscale("log")

    chemin_png = base + ".png"
    plt.savefig(chemin_png, dpi=150)

    print(f"\nGraphique : {chemin_png}")
    print(f"Mesures   : {chemin_csv}")
    _resumer_notes(courbes)

    if not log and _ecart_trop_grand(tracables):
        print("\nAstuce : les valeurs s'étalent sur plusieurs ordres de grandeur, "
              "les courbes basses sont écrasées.\n"
              "         Relance avec --log pour une échelle logarithmique.")

    if afficher:
        plt.show()
    plt.close()

    return {"png": chemin_png, "csv": chemin_csv}


# --- interne ---------------------------------------------------------------

def _ecart_trop_grand(courbes: List[Courbe], facteur: float = 100.0) -> bool:
    """Les mesures s'étalent-elles sur assez d'ordres de grandeur pour justifier --log ?"""
    valeurs = [v for c in courbes for v in c.valeurs if v is not None and v > 0]
    return len(valeurs) > 1 and max(valeurs) / min(valeurs) > facteur


def _label_y(mode: str) -> str:
    if mode == ITERATIONS:
        return "Nombre moyen d'itérations (divisions)"
    return "Temps moyen (secondes)"


def _titre(mode: str, log: bool) -> str:
    debut = ("Comparaison de la complexité en Itérations : " if mode == ITERATIONS
             else "Comparaison des performances : ")
    return debut + ("Échelle Log" if log else "Échelle Linéaire")


def _chemin_de_base(sortie: Optional[str], mode: str, dataset_nom: str) -> str:
    if sortie:
        dossier = os.path.dirname(sortie)
        if dossier:
            os.makedirs(dossier, exist_ok=True)
        return os.path.splitext(sortie)[0]
    os.makedirs(DOSSIER_SORTIE, exist_ok=True)
    horodatage = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(DOSSIER_SORTIE, f"bench_{mode}_{dataset_nom}_{horodatage}")


def _ecrire_csv(chemin: str, courbes: List[Courbe], x: List[int], mode: str) -> None:
    unite = "secondes" if mode == TEMPS else "iterations"
    with open(chemin, "w", newline="", encoding="utf-8") as fichier:
        graveur = csv.writer(fichier, delimiter=";")
        graveur.writerow(["algorithme", "unite"] + [f"{d}_chiffres" for d in x])
        for courbe in courbes:
            ligne = ["" if v is None else f"{v:.9g}" for v in courbe.valeurs]
            # Une courbe filtrée (mode iterations) n'a aucune valeur : on complète.
            ligne += [""] * (len(x) - len(ligne))
            graveur.writerow([courbe.label, unite] + ligne)


def _resumer_notes(courbes: List[Courbe]) -> None:
    avec_notes = [c for c in courbes if c.notes]
    if not avec_notes:
        return
    print("\nRemarques :")
    for courbe in avec_notes:
        for note in courbe.notes:
            print(f"  - {courbe.label} : {note}")
