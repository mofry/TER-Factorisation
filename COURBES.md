# Tracer les courbes de performance



## 1. Installation

```bash
make install          # crée .venv et installe les dépendances
```

ou, à la main :

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Toutes les commandes ci-dessous s'écrivent avec `.venv/bin/python` (ou
`python3` si ton environnement est déjà activé).

## 2. Découvrir ce qui est disponible

```bash
.venv/bin/python bench.py --liste
```

Cette commande affiche, sans rien lancer :

- les  existants, avec leur clé (`naif`, `fermat`, `rho-opti`…),
  leur description, leurs paramètres réglables, et s'ils sont chargeables ;
- les **jeux de test** (`--dataset`) et ce que chacun représente.



## 3. Tracer une comparaison

```bash
.venv/bin/python bench.py naif fermat rho
```

On liste simplement les clés des algorithmes à comparer. Le script :

1. génère les nombres à factoriser,
2. mesure chaque algorithme sur chaque taille de nombre,
3. affiche le graphique et l'enregistre dans `courbes/`.

Deux fichiers sont produits à chaque exécution, avec le même nom :

- `courbes/bench_<mode>_<dataset>_<date>.png` — le graphique ;
- `courbes/bench_<mode>_<dataset>_<date>.csv` — les valeurs mesurées, utiles
  quand deux courbes se superposent ou pour refaire un tracé ailleurs.

## 4. Les options utiles

| Option | Effet |
|---|---|
| `--dataset`, `-d` | Quel type de nombres factoriser (défaut `random`). |
| `--mode`, `-m` | `temps` (défaut) ou `iterations`. |
| `--chiffres MIN MAX`, `-c` | Plage de tailles testées (défaut `5 15`, maximum 19). |
| `--repetitions`, `-r` | Nombre de tirages par taille (défaut 10). 
| `--timeout`, `-t` | Secondes max par algo et par taille (défaut 60). |
| `--log` | Échelle logarithmique en ordonnée. |
| `--sortie`, `-o` | Choisir le nom du fichier produit. |
| `--pas-afficher` | Enregistrer sans ouvrir de fenêtre (utile en SSH ou en script). |
| `--titre` | Titre personnalisé. |

### Choisir le bon jeu de test

Chaque algorithme a un cas favorable. Comparer Fermat et le naïf sur des
nombres quelconques ne dit pas grand-chose ; `--liste` indique pour chaque algo
son `jeu de test conseillé`.

```bash
# Fermat sur son terrain : p et q très proches
.venv/bin/python bench.py fermat fermat-opti -d optimal_fermat --log

# Le naïf sur le sien : un tout petit facteur
.venv/bin/python bench.py naif roue6 roue30 -d optimal_naif --log
```

### Comparer en itérations plutôt qu'en temps

Les deux métriques ne classent pas les algorithmes dans le même ordre, et c'est
un résultat, pas un bug. `naif-pente` fait environ **deux fois moins
d'itérations** que le naïf, mais met **deux fois plus de temps** : chacune de
ses itérations coûte plusieurs divisions flottantes et deux `floor()`, là où le
naïf ne fait qu'un modulo. Le gain en itérations ne se traduit pas en gain de
temps.

- `--mode iterations` mesure l'idée algorithmique, indépendamment de la machine
  et de la qualité de l'implémentation Python.
- `--mode temps` (défaut) mesure ce que ça coûte réellement.

Pour un rapport, les deux valent la peine d'être montrées.

```bash
.venv/bin/python bench.py naif-compte naif-pente -m iterations --log
```

Attention : `naif` et `naif-compte` sont le même algorithme ; c'est
`naif-compte` qu'il faut prendre comme référence en mode itérations.

### Faire varier un paramètre

Certains algorithmes ont des réglages. La syntaxe est `algo:param=valeur` :

```bash
.venv/bin/python bench.py rho-opti:M=200
```

Et avec plusieurs valeurs séparées par des virgules, on obtient **une courbe par
valeur** — pratique pour calibrer un paramètre :

```bash
.venv/bin/python bench.py rho-opti:M=50,200,1000 rho -d optimal_rho --log
```

Pour fixer deux paramètres à la fois, on les sépare par un point-virgule
(à mettre entre guillemets à cause du shell) :

```bash
.venv/bin/python bench.py "crible:borne_B=2000;taille_intervalle=10000"
```

Un seul paramètre peut être balayé à la fois.



## . Ajouter un algorithme au catalogue

Un seul fichier à modifier : [benchmark/registre.py](benchmark/registre.py).
Ajoute une entrée à la liste `CATALOGUE` :

```python
Algo(
    cle="mon-algo",                   # ce qu'on tape en ligne de commande
    label="Mon algorithme",           # ce qui apparaît dans la légende
    module="mon_module",              # fichier .py (sans le chemin ni le .py)
    fonction="ma_fonction",           # nom de la fonction dans ce fichier
    description="Ce qu'il fait, en une phrase.",
    famille="optimisé",               # "classique" ou "optimisé"
    forme=FACTEURS,                   # voir ci-dessous
    parametres=[
        Parametre("M", 100, "À quoi sert ce réglage."),
    ],
    dataset_conseille="optimal_rho",
),
```

Le champ `forme` décrit ce que renvoie la fonction :

| Valeur | Retour attendu | Exemple |
|---|---|---|
| `FACTEURS` | la liste des facteurs premiers | `[3, 5, 7]` |
| `FACTEURS_ITERATIONS` | un couple `(facteurs, itérations)` | `([3, 5, 7], 42)` |
| `PAIRE` | un couple `(p, q)` | `(4999, 5003)` |

Seul `FACTEURS_ITERATIONS` donne accès à `--mode iterations`.

La fonction doit accepter le nombre à factoriser en premier argument, et ses
réglages en arguments nommés : `ma_fonction(n, M=100)`.

Les dossiers `algos_classiques/` et `optimisations/` sont automatiquement sur le
chemin d'import, donc `module="opti_naif"` suffit — pas besoin de préfixe.

## 8. En cas de problème

**`[!] Algorithme inconnu : 'xxx'`**
La clé n'existe pas. `bench.py --liste` donne la liste exacte.

**Un algorithme apparaît `[INDISPONIBLE]` dans `--liste`**
Son module ne s'importe pas ; la cause exacte est affichée juste en dessous
(souvent une dépendance manquante ou un import cassé).

**`ERREUR RecursionError`**
L'algorithme récursif est allé trop profond sur ce nombre. Réduis
`--chiffres MAX` ou change de jeu de test.

**Tout est très lent**
Baisse `--repetitions` (par ex. `-r 3`), réduis `--chiffres` et mets un
`--timeout` court : `-c 5 11 -r 3 -t 10`.

**Aucune fenêtre ne s'ouvre**
Normal en SSH ou sans serveur graphique. Le PNG est quand même écrit dans
`courbes/` ; ajoute `--pas-afficher` pour éviter l'attente.

## 9. Note sur les traces CSV

Les algorithmes de `optimisations/opti_naif.py` peuvent enregistrer une trace
détaillée de chaque division testée. Cette trace est **désactivée par défaut** :
active, elle fausse les mesures de performance (on chronomètre l'écriture
disque autant que l'algorithme). Pour la réactiver ponctuellement :

```python
import opti_naif
opti_naif.TRACE_CSV = True
```
