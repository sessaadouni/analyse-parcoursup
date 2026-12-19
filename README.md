# analyse-parcoursup

Analyse des candidatures ParcourSup de quatre BUT de l'IUT de Villetaneuse (RT, GEII, INFO, SD), réalisée pour la SAE Passerelle S3.

Sidi ESSAADOUNI, en binôme avec Beifang CHEN. Encadrement : David HEBERT.

Objectif : étudier ce qui explique la décision des jurys et proposer un classement des candidats.

## Contenu

| Notebook | Rôle |
|---|---|
| `01_comprendre_les_donnees` | structure des exports, différences entre les formats 2022 et 2023 |
| `02_nettoyage` | tables propres en format long, journal des corrections |
| `03_exploration` | profils des candidats, taux de classement, hypothèses |
| `04_modelisation` | tests statistiques, comparaison de modèles de score |
| `05_classement` | classement proposé, comparaison avec le jury, sensibilité |

Le code commun est dans `src/parcoursup` (configuration, chargement, statistiques, score, graphiques).

## Installation

Prérequis : [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run nbstripout --install
uv run pre-commit install
```

Les fichiers ParcourSup vont dans `data/raw/` (voir `data/README.md`). Ils ne sont pas versionnés.

## Utilisation

```bash
uv run jupyter lab                                  # notebooks, à exécuter dans l'ordre
uv run python outils/exporter.py                    # exécute tout et génère les rapports
uv run python outils/exporter.py 03                 # un seul notebook
uv run python outils/exporter.py --sans-execution   # régénère les HTML sans réexécuter
uv run pytest                                       # tests
```

Les rapports sont générés dans `rapport/` :

- `rapport_complet.html` : les cinq notebooks réunis, avec page de titre et sommaire ;
- `<notebook>.html` : version avec le code (replié) ;
- `<notebook>_public.html` : version sans code.

## Structure

```
├── data/            raw, interim, processed (non versionné)
├── notebooks/
├── outils/          exporter.py
├── rapport/         exports HTML (non versionné)
├── src/parcoursup/
└── tests/
```

## Données

Les exports sont pseudonymisés mais restent des données personnelles. Ils sont exclus du dépôt par le `.gitignore`, et les sorties des notebooks sont retirées à chaque commit par nbstripout.

## Licence

MIT pour le code. Les données ne sont pas concernées.
