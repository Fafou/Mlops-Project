FROM python:3.12-slim AS builder
WORKDIR /app
RUN pip install poetry
COPY pyproject.toml poetry.lock ./
RUN python -m venv /venv && . /venv/bin/activate && poetry install --only main --no-root

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /venv /venv
COPY src ./src
COPY models ./models
ENV PATH="/venv/bin:$PATH" PYTHONPATH=/app/src
RUN useradd --create-home appuser
USER appuser
CMD ["uvicorn", "toxiguard.api.main:app", "--host", "0.0.0.0", "--port", "8000"]