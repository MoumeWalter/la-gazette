# Contribuer

## Environnement

Crée un environnement virtuel et installe les dépendances :

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -e ".[dev]"
```

## Tests

Lance les tests avant chaque commit :

```bash
bin/test
```

## Qualité du code

Vérifie le code avec Ruff :

```bash
python -m ruff check .
```

## Branches

Les nouvelles fonctionnalités doivent être développées sur une branche commençant par `feature/` :

```bash
git switch -c feature/ma-fonctionnalite
```

## Commits

Les messages de commit doivent être clairs et décrire l’intention du changement.

Exemple :

```text
feat: add Liberation RSS collector
```

## Équipe

- Darrel Ng : contribution via branche `feature/`, pull request vers `main` et validation par la CI.