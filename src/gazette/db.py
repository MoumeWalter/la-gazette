from __future__ import annotations

import os

import psycopg


def connect() -> psycopg.Connection:
    return psycopg.connect(
        host=os.environ.get("GAZETTE_POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("GAZETTE_POSTGRES_PORT", "5432")),
        dbname=os.environ.get("GAZETTE_POSTGRES_DB", "gazette"),
        user=os.environ.get("GAZETTE_POSTGRES_USER", "gazette"),
        password=os.environ.get("GAZETTE_POSTGRES_PASSWORD", "gazette"),
    )
