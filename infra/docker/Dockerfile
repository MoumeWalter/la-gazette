FROM python:3.12-slim AS builder

WORKDIR /app

COPY pyproject.toml ./
RUN python -m pip install --no-cache-dir --upgrade pip

COPY src ./src
RUN python -m pip install --no-cache-dir .

FROM python:3.12-slim AS runtime

WORKDIR /app

RUN useradd --create-home --shell /bin/false gazette\
    && mkdir -p /app/data \
    && chown gazette:gazette /app/data

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY src ./src

USER gazette

CMD ["python", "-m", "gazette.cli"]