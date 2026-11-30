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


# Contribuer à la-gazette

## Workflow

1. Créer une branche depuis `main` : `git checkout -b feature/mon-nom`
2. Faire ses modifications
3. Lancer les vérifications avant de pousser :
   - `ruff check .`
   - `pytest`
4. Pousser : `git push -u origin feature/mon-nom`
5. Ouvrir une PR vers `main`
6. Attendre que `tests` et `image` soient verts
7. Fusionner

## Astuce Git Bash (Windows)

Pour monter un volume avec Docker sous Git Bash, préfixer la commande :

```bash
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd)/data:/app/data" ...
```

## Règles

- Toute modification passe par une PR
- `main` est protégé : pas de push direct
- Les tests doivent passer avant de fusionner