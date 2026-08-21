"""Tests de l'outillage de tracé (`bench.py` + paquet `benchmark`)."""
import os
import sys

import pytest

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if RACINE not in sys.path:
    sys.path.insert(0, RACINE)

import bench
from benchmark import datasets, registre, runner, tracer


# --- Registre --------------------------------------------------------------

def test_toutes_les_cles_sont_uniques():
    cles = registre.cles()
    assert len(cles) == len(set(cles))


@pytest.mark.parametrize("algo", registre.CATALOGUE, ids=lambda a: a.cle)
def test_chaque_algo_du_catalogue_est_chargeable(algo):
    raison = algo.indisponibilite()
    assert raison is None, f"{algo.cle} n'est pas importable : {raison}"


@pytest.mark.parametrize("algo", registre.CATALOGUE, ids=lambda a: a.cle)
def test_chaque_algo_declare_un_dataset_connu(algo):
    assert algo.dataset_conseille in datasets.DESCRIPTIONS


def test_cle_inconnue_donne_un_message_utile():
    with pytest.raises(KeyError, match="--liste"):
        registre.get("nexiste-pas")


# --- Analyse de la ligne de commande ---------------------------------------

def test_selection_simple():
    assert bench.analyser_selection("naif") == [("naif", {})]


def test_selection_avec_parametre():
    assert bench.analyser_selection("rho-opti:M=200") == [("rho-opti", {"M": 200})]


def test_balayage_produit_une_courbe_par_valeur():
    assert bench.analyser_selection("rho-opti:M=50,200") == [
        ("rho-opti", {"M": 50}),
        ("rho-opti", {"M": 200}),
    ]


def test_plusieurs_parametres_fixes():
    cle, reglages = bench.analyser_selection("crible:borne_B=2000;taille_intervalle=100")[0]
    assert cle == "crible"
    assert reglages == {"borne_B": 2000, "taille_intervalle": 100}


def test_double_balayage_est_refuse():
    with pytest.raises(ValueError, match="deux paramètres"):
        bench.analyser_selection("crible:borne_B=1,2;taille_intervalle=3,4")


def test_valeur_non_entiere_est_refusee():
    with pytest.raises(ValueError, match="non entière"):
        bench.analyser_selection("rho-opti:M=beaucoup")


def test_reglage_sans_egal_est_refuse():
    with pytest.raises(ValueError, match="mal écrit"):
        bench.analyser_selection("rho-opti:M200")


def test_parametre_inconnu_est_refuse():
    with pytest.raises(KeyError, match="Paramètre"):
        runner.preparer("naif", {"M": 10})


# --- Datasets --------------------------------------------------------------

def test_construire_respecte_la_plage_de_chiffres():
    jeu = datasets.construire("random", repetitions=1, chiffres_min=6, chiffres_max=8)
    assert sorted(jeu) == ["6_chiffres", "7_chiffres", "8_chiffres"]
    for cle, nombres in jeu.items():
        for n in nombres:
            assert len(str(n)) == datasets.nb_chiffres(cle)


def test_dataset_inconnu_est_refuse():
    with pytest.raises(KeyError, match="Disponibles"):
        datasets.construire("nawak")


# --- Mesure ----------------------------------------------------------------

def test_mesure_en_temps_remplit_une_valeur_par_categorie():
    jeu = datasets.construire("optimal_naif", repetitions=2, chiffres_min=5, chiffres_max=7)
    courbes = [runner.preparer("naif", {})]
    categories = runner.mesurer(courbes, jeu, mode=runner.TEMPS, timeout=20, bavard=False)

    assert len(categories) == 3
    assert len(courbes[0].valeurs) == 3
    assert all(v is not None and v >= 0 for v in courbes[0].valeurs)


def test_mode_iterations_ecarte_les_algos_non_instrumentes():
    jeu = datasets.construire("optimal_naif", repetitions=1, chiffres_min=5, chiffres_max=6)
    instrumente = runner.preparer("naif-compte", {})
    muet = runner.preparer("naif", {})

    runner.mesurer([instrumente, muet], jeu, mode=runner.ITERATIONS, timeout=20, bavard=False)

    assert all(v is not None for v in instrumente.valeurs)
    assert muet.valeurs == []
    assert muet.notes == ["ne rapporte pas ses itérations"]


def _courbe_factice(cle, appel):
    """Une Courbe bâtie sur une fonction arbitraire, pour tester le runner seul."""
    return runner.Courbe(cle=cle, label=cle, algo=registre.get("naif"),
                         reglages={}, appel=appel)


def test_le_timeout_abandonne_les_tailles_suivantes():
    jeu = {"5_chiffres": [10007], "6_chiffres": [100003], "7_chiffres": [1000003]}

    def trop_lent(n):
        while True:               # interrompu par le minuteur du runner
            pass

    courbe = _courbe_factice("lent", trop_lent)
    runner.mesurer([courbe], jeu, mode=runner.TEMPS, timeout=0.3, bavard=False)

    # Une valeur par catégorie, toutes vides, et une seule attente d'1 timeout :
    # les tailles suivantes sont abandonnées sans être réessayées.
    assert courbe.valeurs == [None, None, None]
    assert len(courbe.notes) == 1
    assert "TIMEOUT" in courbe.notes[0]
    assert "5_chiffres" in courbe.notes[0]


def test_une_erreur_algo_est_consignee_sans_faire_planter():
    jeu = {"5_chiffres": [10007], "6_chiffres": [100003]}

    def casse(n):
        raise ZeroDivisionError("boum")

    courbe = _courbe_factice("casse", casse)
    runner.mesurer([courbe], jeu, mode=runner.TEMPS, timeout=5, bavard=False)

    assert courbe.valeurs == [None, None]
    assert "ZeroDivisionError" in courbe.notes[0]


def test_un_reglage_apparait_dans_le_label():
    assert runner.preparer("rho-opti", {"M": 250}).label.endswith("(M=250)")
    assert "(" not in runner.preparer("rho-opti", {}).label


# --- Tracé -----------------------------------------------------------------

def test_le_trace_produit_un_png_et_un_csv(tmp_path):
    jeu = datasets.construire("optimal_naif", repetitions=2, chiffres_min=5, chiffres_max=6)
    courbes = [runner.preparer("naif", {}), runner.preparer("roue6", {})]
    categories = runner.mesurer(courbes, jeu, mode=runner.TEMPS, timeout=20, bavard=False)

    sortie = tmp_path / "essai.png"
    chemins = tracer.tracer(courbes, categories, mode=runner.TEMPS,
                            dataset_nom="optimal_naif", sortie=str(sortie),
                            afficher=False)

    assert os.path.exists(chemins["png"])
    assert os.path.exists(chemins["csv"])

    lignes = open(chemins["csv"], encoding="utf-8").read().splitlines()
    assert lignes[0].startswith("algorithme;unite;5_chiffres;6_chiffres")
    assert len(lignes) == 3  # en-tête + 2 algos


def test_csv_ecrit_meme_sans_aucune_mesure(tmp_path):
    courbe = runner.preparer("naif", {})
    courbe.valeurs = [None, None]

    chemins = tracer.tracer([courbe], ["5_chiffres", "6_chiffres"],
                            sortie=str(tmp_path / "vide.png"), afficher=False)

    assert chemins["png"] is None
    assert os.path.exists(chemins["csv"])


# --- Bout en bout ----------------------------------------------------------

def test_cli_liste_reussit(capsys):
    assert bench.main(["--liste"]) == 0
    sortie = capsys.readouterr().out
    assert "ALGORITHMES DISPONIBLES" in sortie
    assert "JEUX DE TEST" in sortie
    assert "[INDISPONIBLE]" not in sortie


def test_cli_sans_algo_renvoie_une_erreur(capsys):
    assert bench.main([]) == 1
    assert "--liste" in capsys.readouterr().out


def test_cli_algo_inconnu_renvoie_une_erreur(capsys):
    assert bench.main(["pas-un-algo"]) == 1
    assert "inconnu" in capsys.readouterr().out


def test_cli_complet(tmp_path):
    sortie = tmp_path / "cli.png"
    code = bench.main([
        "naif", "roue30",
        "--dataset", "optimal_naif",
        "--chiffres", "5", "7",
        "--repetitions", "2",
        "--timeout", "20",
        "--log",
        "--pas-afficher",
        "--silencieux",
        "--sortie", str(sortie),
    ])
    assert code == 0
    assert sortie.exists()
    assert (tmp_path / "cli.csv").exists()


# --- Non-régression : la trace CSV ne doit rien coûter -------------------
# Bug historique : les algorithmes de opti_naif construisaient un dictionnaire
# de trace (avec divisions flottantes) à chaque itération, même trace éteinte.
# Résultat : ils paraissaient plus lents que le naïf de référence alors qu'ils
# font moins d'itérations.

def test_la_trace_est_eteinte_par_defaut():
    import opti_naif
    assert opti_naif.TRACE_CSV is False


def test_aucun_csv_parasite_n_est_ecrit(tmp_path, monkeypatch):
    import opti_naif
    monkeypatch.chdir(tmp_path)

    for n in (250099, 490261, 1000003 * 17):
        opti_naif.roue_de_factorisation_base6(n)
        opti_naif.roue_de_factorisation_base30(n)
        opti_naif.algo_naif(n)
        opti_naif.opti_algo_naif_saut_pair(n)

    assert list(tmp_path.iterdir()) == []


def test_les_resultats_sont_identiques_trace_allumee_ou_eteinte(tmp_path, monkeypatch):
    import opti_naif
    monkeypatch.chdir(tmp_path)
    nombres = [250099, 490261, 25009997]

    eteinte = [opti_naif.roue_de_factorisation_base6(n) for n in nombres]
    monkeypatch.setattr(opti_naif, "TRACE_CSV", True)
    allumee = [opti_naif.roue_de_factorisation_base6(n) for n in nombres]

    assert eteinte == allumee
    assert (tmp_path / "naif_roue_factorisation.csv").exists()


def test_instrumenter_le_naif_ne_le_ralentit_pas():
    """opti_naif.algo_naif est le naïf de référence + un compteur.

    Les deux doivent rester du même ordre de grandeur. La borne est large
    (facteur 3) pour ne pas dépendre de la charge machine, mais elle attrape
    la régression d'origine, qui était d'un facteur ~4.
    """
    import time
    import opti_naif
    from algo_naif import algo_naif as naif_reference

    nombres = [10**12 + 39, 10**12 + 61, 10**12 + 63]

    def chronometrer(fonction):
        debut = time.perf_counter()
        for n in nombres:
            fonction(n)
        return time.perf_counter() - debut

    reference = chronometrer(naif_reference)
    instrumente = chronometrer(opti_naif.algo_naif)

    assert instrumente < reference * 3, (
        f"le naïf instrumenté est {instrumente / reference:.1f}x plus lent "
        f"que la référence — la trace est-elle bien gardée par `if TRACE_CSV:` ?"
    )
