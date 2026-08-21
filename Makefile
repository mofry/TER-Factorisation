VENV=.venv
PYTHON=$(VENV)/bin/python
PIP=$(VENV)/bin/pip
BENCH=$(PYTHON) bench.py

.PHONY: help venv install test courbes-liste courbes-fermat courbes-naif \
        courbes-rho courbes-crible courbes-etat-art courbes-iterations \
        courbes-interpolation

help:
	@echo "Cibles disponibles :"
	@echo "  make install           Crée .venv et installe les dépendances"
	@echo "  make test              Lance les tests"
	@echo ""
	@echo "  make courbes-liste     Liste les algorithmes et jeux de test"
	@echo "  make courbes-etat-art  Naïf vs Fermat vs Pollard rho"
	@echo "  make courbes-fermat    Fermat vs Fermat optimisé"
	@echo "  make courbes-naif      Naïf vs roues de factorisation"
	@echo "  make courbes-rho       Pollard rho vs version optimisée (balayage de M)"
	@echo "  make courbes-crible    Crible quadratique vs version optimisée"
	@echo "  make courbes-iterations  Comparaison en nombre d'itérations"
	@echo "  make courbes-interpolation  Naïf vs pente vs interpolation (itérations)"
	@echo ""
	@echo "Pour tout le reste : $(PYTHON) bench.py --help    (voir aussi COURBES.md)"

venv:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip

install: venv
	$(PIP) install -r requirements.txt

test:
	$(PYTHON) -m pytest -q

# --- Courbes prêtes à l'emploi --------------------------------------------

courbes-liste:
	$(BENCH) --liste

courbes-etat-art:
	$(BENCH) naif fermat rho --dataset random --chiffres 5 12 --timeout 30 --log

courbes-fermat:
	$(BENCH) fermat fermat-opti --dataset optimal_fermat --chiffres 5 14 --timeout 30 --log

courbes-naif:
	$(BENCH) naif roue6 roue30 --dataset optimal_naif --chiffres 5 15 --timeout 30 --log

courbes-rho:
	$(BENCH) rho rho-opti:M=50,200,1000 --dataset optimal_rho --chiffres 5 14 --timeout 30 --log

courbes-crible:
	$(BENCH) crible crible-opti --dataset random --chiffres 5 12 --repetitions 5 --timeout 20 --log

courbes-iterations:
	$(BENCH) naif-compte naif-pente naif-saut-pair --mode iterations \
	         --dataset optimal_naif_avec_saut --chiffres 5 12 --timeout 30 --log

courbes-interpolation:
	$(BENCH) naif-compte naif-pente interpolation --mode iterations \
	         --dataset optimal_naif_avec_saut --chiffres 5 12 --timeout 60 --log
