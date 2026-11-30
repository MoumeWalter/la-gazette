# Architecture cible — La gazette

Statut : schéma de principe à relire collectivement.
Les choix principaux sont validés ; les détails de déploiement,
les droits de réutilisation, le fuseau de publication et les paramètres
de supervision restent à préciser.

## 1. Vue d'ensemble

La gazette est un pipeline quotidien orchestré par Apache Airflow,
qui collecte les métadonnées autorisées depuis les flux RSS des éditeurs,
les nettoie et les déduplique, les regroupe par thèmes, puis génère
une édition HTML statique servie par Nginx.

Les traitements sont exécutés par des conteneurs Python, orchestrés
chaque matin par Apache Airflow. Les données brutes sont conservées en JSONL ;
les données propres, les thèmes et les éditions sont enregistrés dans
PostgreSQL. Prometheus, Pushgateway et Grafana assurent la supervision.

## 2. Schéma

```mermaid
flowchart LR
    A[Scheduler Airflow] --> P[DAG gazette quotidien]

    subgraph Collecte
        R[Flux RSS des éditeurs] --> C1[Collecte]
    end

    C1 -->|Items bruts autorisés| B[Stockage brut JSONL]
    B -->|Articles bruts| C2[Nettoyage et contrôle qualité]
    C2 -->|Articles propres| D[(PostgreSQL)]
    D -->|Articles du jour| E[Regroupement par thèmes]
    E -->|Thèmes du jour| F[Génération de l'édition HTML]
    F -->|Édition candidate| G[Contrôles avant publication]
    G -->|Édition validée| H[Publication et archives datées]
    H --> I[Nginx]
    I --> U[Consultation de l'édition]

    P --> M[Pushgateway]
    M --> PR[Prometheus]
    PR --> G2[Grafana et alertes]
    P --> J[Journal structuré]

    A -.-> P
    P -.-> M
    P -.-> J
    C1 -.-> J
    C2 -.-> J
    E -.-> J
    F -.-> J
    G -.-> J
    H -.-> J
```

## 3. Composants et responsabilités

| Composant | Rôle | Entrées | Sorties |
|---|---|---|---|
| Airflow Scheduler | Déclencher le DAG quotidien avant 7 h et gérer les dépendances | Configuration du DAG | Lancement des tâches |
| DAG Airflow | Ordonner les étapes, gérer les reprises et exposer l'historique | Configuration versionnée | Exécutions, statuts et journaux |
| Tâches Python | Exécuter la collecte, le nettoyage, le regroupement, la génération et les contrôles | Configuration, données persistantes | Résultats, journaux et métriques |
| Collecte RSS | Récupérer les titres, extraits, liens et dates autorisés | Flux RSS des éditeurs | Items bruts en JSONL |
| Stockage brut | Conserver les métadonnées autorisées et leur provenance | Items bruts | Fichiers JSONL datés |
| Nettoyage et qualité | Normaliser les champs, contrôler les dates, éliminer les doublons | Articles bruts | Articles propres |
| PostgreSQL métier | Conserver les articles propres, thèmes et éditions | Articles propres, résultats | Données interrogeables |
| Airflow metadata database | Conserver l'historique des DAG, exécutions, tentatives et journaux | Airflow | Données d'orchestration |
| Regroupement | Former des groupes à partir de TF-IDF et de la classification hiérarchique | Titres et extraits propres | Thèmes, termes caractéristiques, paramètres |
| Génération HTML | Créer l'édition candidate à partir des thèmes et des articles | Thèmes, articles, configuration | Fichiers HTML et manifeste |
| Contrôles | Vérifier la fraîcheur, les champs, les liens et les droits de diffusion | Édition candidate, données de référence | Édition validée ou rejetée |
| Publication | Rendre l'édition accessible et conserver les archives datées | Édition validée | Répertoire de publication et archives |
| Nginx | Servir les fichiers HTML en lecture seule | Répertoire de publication | Édition accessible |
| Supervision | Collecter les métriques, afficher les tableaux de bord et déclencher les alertes | Pushgateway, journaux, contrôles | Métriques, tableaux de bord, alertes |

## 4. Données échangées

| Étape | Donnée échangée | Format ou support |
|---|---|---|
| Éditeurs vers collecte | Titres, extraits, liens, dates et métadonnées autorisées | Flux RSS |
| Collecte vers stockage brut | Items bruts avec source, URL, date de collecte et provenance | JSONL |
| Stockage brut vers nettoyage | Articles bruts | JSONL |
| Nettoyage vers PostgreSQL | Articles propres, identifiants, dates normalisées et empreintes de déduplication | PostgreSQL |
| PostgreSQL vers regroupement | Articles du jour, titres et extraits autorisés | Requêtes PostgreSQL |
| Regroupement vers génération | Thèmes, membres, termes caractéristiques et paramètres | PostgreSQL et fichiers de résultats |
| Génération vers contrôle | Édition candidate, manifeste et liste des contrôles | HTML, JSON et fichiers de contrôle |
| Contrôle vers publication | Édition validée et métadonnées de publication | Fichiers HTML et manifeste |
| Publication vers Nginx | Édition courante et archives datées | Répertoire persistant en lecture seule |
| Pipeline vers supervision | Compteurs, statuts, durées, dates et erreurs | Pushgateway |
| Supervision | Métriques collectées et alertes évaluées | Prometheus et Grafana |
| Pipeline et services | Journaux techniques et structurés | Journaux applicatifs et journaux Airflow |

## 5. Lieux d'exécution

| Élément | Lieu d'exécution | Persistance |
|---|---|---|
| Airflow Scheduler et workers | Conteneurs Docker | Configuration versionnée |
| DAG Airflow | Dépôt Git, monté ou déployé dans les conteneurs | Configuration versionnée |
| Pipeline Python | Conteneurs Docker | Volumes persistants |
| JSONL | Volume Docker ou répertoire hôte | Persistant, hors Git |
| PostgreSQL métier | Conteneur Docker | Volume persistant, hors Git |
| Airflow metadata database | Conteneur Docker | Volume persistant, hors Git |
| Éditions HTML et archives | Volume de publication | Persistant, hors Git |
| Nginx | Conteneur Docker | Accès en lecture seule au répertoire de publication |
| Prometheus | Conteneur Docker | Volume persistant |
| Pushgateway | Conteneur Docker | Volume persistant |
| Grafana | Conteneur Docker | Volume persistant |
| CI et construction d'image | GitHub Actions | Artefacts et image versionnée |
| Déploiement | Ansible depuis une machine de l'équipe vers le serveur | Configuration versionnée |

## 6. Sécurité et périmètre de publication

Les secrets ne seront pas stockés dans Git. Ils seront fournis
par un mécanisme à définir, avec des permissions limitées.

Nginx ne servira que le répertoire de publication. Les fichiers JSONL,
la base PostgreSQL, les journaux internes, les configurations sensibles
et les secrets ne seront pas exposés.

La base de métadonnées d'Airflow et la base métier de La gazette seront
séparées. Cette séparation limite les dépendances entre l'orchestration
et les données du projet, et facilite les sauvegardes.

L'adresse de consultation, HTTPS, les éventuelles restrictions d'accès
et la durée de conservation des archives restent à définir selon
l'infrastructure et les droits de réutilisation.

## 7. Points à préciser

- Fuseau de référence de l'édition et règle exacte de fraîcheur.
- Droits de réutilisation, de diffusion et d'archivage des sources.
- Version de Python, dépendances, organisation des modules et commandes.
- Version d'Airflow, exécuteur retenu et configuration des connexions.
- Schéma PostgreSQL, contraintes d'unicité et stratégie de migration.
- Workflows GitHub Actions, registre ou transfert d'images et quotas.
- Accès au serveur, privilèges, sauvegardes, restauration et retour arrière.
- Seuils, rétentions, canal de notification et procédures de relance.
- Détails de l'évaluation du regroupement et de l'échantillon annoté.