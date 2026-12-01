# La Gazette

La Gazette est un projet de veille presse quotidien. Il collecte des articles depuis des flux RSS, les stocke au format JSONL, puis les prépare pour une analyse ultérieure.

## Fonctionnalités

- Collecte du flux RSS de Libération.
- Stockage des articles bruts au format JSONL.
- Tests unitaires avec pytest.
- Vérification du code avec Ruff.
- Intégration continue avec GitHub Actions.
- Environnement Docker avec PostgreSQL et Airflow.

## Installation

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -e ".[dev]"
```

## Lancer la collecte

```bash
bin/dev
```

Les articles sont enregistrés dans :

```text
data/raw/liberation.jsonl
```

## Lancer les tests

```bash
bin/test
```

## Structure du projet

```text
src/gazette/collect/liberation.py  Collecteur RSS de Libération
src/gazette/cli.py                 Interface en ligne de commande
tests/                             Tests unitaires
infra/docker/                      Dockerfile
docs/                              Documentation
bin/                               Scripts de développement et de test
```
## Base de données locale

`bin/migrate` et `bin/load-sources` se connectent à PostgreSQL sur `localhost`.
Si le port 5432 est déjà utilisé sur votre machine (PostgreSQL installé localement),
choisissez-en un autre :

    echo "GAZETTE_POSTGRES_PORT=5433" > .env
    export GAZETTE_POSTGRES_PORT=5433
    docker compose up -d postgres