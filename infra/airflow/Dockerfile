FROM apache/airflow:3.4.0

COPY --chown=airflow:0 pyproject.toml /opt/gazette/pyproject.toml
COPY --chown=airflow:0 src /opt/gazette/src

RUN pip install --no-cache-dir "apache-airflow==${AIRFLOW_VERSION}" /opt/gazette
