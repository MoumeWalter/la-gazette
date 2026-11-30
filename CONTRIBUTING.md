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
## Workflow de pull request

1. Créer une branche depuis `main` : `git switch -c feature/mon-nom`
2. Lancer `bin/test` et `python -m ruff check .` avant de pousser
3. Pousser : `git push -u origin feature/mon-nom`
4. Ouvrir une PR vers `main`
5. Attendre que les checks `tests` et `image` soient verts
6. Fusionner

`main` est protégé : pas de push direct, PR et CI verte obligatoires.

## Identité Git

Utiliser son vrai nom et l'e-mail de son compte GitHub :

```bash
git config user.name "Prénom Nom"
git config user.email "email@github"
```

## Astuce Git Bash (Windows)

Pour monter un volume Docker sous Git Bash, préfixer la commande :

```bash
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd)/data:/app/data" ghcr.io/moumewalter/la-gazette:<tag>
```
