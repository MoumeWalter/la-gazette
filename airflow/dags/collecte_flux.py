from __future__ import annotations

from datetime import timedelta

import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

with DAG(
    dag_id="collecte_flux",
    description="Collecte des flux RSS puis contrôles de qualité",
    schedule="*/30 * * * *",
    start_date=pendulum.datetime(2026, 12, 1, tz="Europe/Paris"),
    catchup=False,
    max_active_runs=1,
    dagrun_timeout=timedelta(minutes=25),
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["gazette", "collecte", "qualite"],
):
    collecter = BashOperator(
        task_id="collecter",
        bash_command="python -m gazette.collecte --output /opt/airflow/articles_bruts",
        execution_timeout=timedelta(minutes=10),
    )

    # Les contrôles tournent après chaque collecte, même si elle a échoué
    # (trigger_rule="all_done") : c'est justement là qu'il faut alerter.
    # Pas de reprise (retries=0) : un contrôle en échec ne doit envoyer
    # qu'une alerte, pas une par tentative.
    controler = BashOperator(
        task_id="controler",
        bash_command=(
            "python -m gazette.qualite.controles --root /opt/airflow/articles_bruts"
        ),
        trigger_rule="all_done",
        retries=0,
        execution_timeout=timedelta(minutes=5),
    )

    collecter >> controler
