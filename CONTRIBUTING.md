# Contribuer à la-gazette

## Workflow de contribution

1. Créer une branche depuis `main` : `git checkout -b feature/mon-nom`
2. Faire ses modifications
3. Lancer les vérifications avant de pousser :
   - `ruff check .`
   - `pytest`
4. Pousser : `git push -u origin feature/mon-nom`
5. Ouvrir une PR vers `main`
6. Attendre que `tests` et `image` soient verts
7. Fusionner

## Règles

- Toute modification passe par une PR.
- `main` est protégé : pas de push direct.
- Les tests doivent passer avant de fusionner.
- Utiliser son vrai nom et son e-mail GitHub dans la configuration Git :
  `git config user.name "Prénom Nom"` et `git config user.email "email@github"`.

## Astuce Git Bash (Windows)

Pour monter un volume Docker sous Git Bash, préfixer la commande :

```bash
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd)/data:/app/data" ghcr.io/moumewalter/la-gazette:<tag>
```

## Équipe

- Walter Moume : socle du projet, collecteur RSS, image Docker, CI/CD et documentation.
- Darrel Ng : contribution via branche `feature/`, pull request vers `main` et validation par la CI.
- Yannick Ongolo : tests des dates (`tests/test_dates.py`), via branche `feature/`, pull request vers `main` et validation par la CI.