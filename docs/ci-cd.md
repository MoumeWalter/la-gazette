# CI/CD

Le projet utilise GitHub Actions pour vérifier automatiquement le code à chaque push sur `main` ou sur une branche `feature/**`, ainsi qu’à chaque pull request vers `main`.

## Pipeline

La CI exécute les étapes suivantes :

1. Récupération du dépôt.
2. Installation de Python 3.12.
3. Installation des dépendances du projet et des dépendances de développement.
4. Vérification du code avec Ruff.
5. Exécution des tests unitaires avec pytest.

## Fichier de configuration

La configuration se trouve dans `.github/workflows/ci.yml`.

## Lancement local

Pour lancer les tests localement :

```bash
bin/test
```

Pour lancer la collecte de Libération localement :

```bash
bin/dev
```

## Docker

Le fichier `docker-compose.yml` définit :

- une base PostgreSQL pour les données de la gazette ;
- une base PostgreSQL pour Airflow ;
- le service applicatif `app`, construit à partir de `infra/docker/Dockerfile`.