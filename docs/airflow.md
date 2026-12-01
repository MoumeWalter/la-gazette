# Orchestration avec Airflow

## Configuration retenue

- Airflow 3.4.0, image construite à partir de `apache/airflow:3.4.0`
  avec le projet installé (`infra/airflow/Dockerfile`).
- Exécuteur `LocalExecutor` : serveur d'API, planificateur et processeur de DAG.
- Base de métadonnées Airflow (`airflow-db`) distincte de la base métier (`postgres`).
- Interface sur `http://localhost:8081` (le port 8080 est souvent déjà utilisé).

## DAG `collecte_flux`

- Exécute `python -m gazette.collecte` toutes les 30 minutes (fuseau Europe/Paris).
- Pas de rattrapage (`catchup=False`), une seule exécution à la fois (`max_active_runs=1`).
- Deux reprises espacées de 2 minutes, délai maximal de 10 minutes par tâche.
- Les fichiers bruts sont écrits dans `articles_bruts/` (monté depuis l'hôte).

## Démarrage

```bash
cp .env.example .env   # puis compléter les secrets
docker compose build airflow-init
docker compose up airflow-init
docker compose up -d airflow-apiserver airflow-scheduler airflow-dag-processor
docker compose exec airflow-scheduler airflow dags unpause collecte_flux
```

Identifiants par défaut : `airflow` / `airflow` (local uniquement).

## État vérifié

- Construction de l'image, initialisation et démarrage des trois services.
- Exécution manuelle du DAG : tâche en succès, fichiers écrits, huit sources
  mises à jour en base avec zéro échec consécutif.
- Chargement du DAG sans erreur d'import avec `DagBag`.

## Non vérifié

- Persistance après recréation des conteneurs.
- Sauvegarde et restauration.
- Comportement sur le serveur de production.
- Alerte en cas d'échec ou d'absence d'exécution.

## Limites connues

- Mots de passe de développement dans `docker-compose.yml` : à externaliser
  avant tout déploiement.
- Le service `app` lance encore l'ancien collecteur (`gazette.cli`).
- Une tâche échoue si le serveur d'API d'Airflow est injoignable ;
  les reprises bornées ne couvrent pas une panne longue.
