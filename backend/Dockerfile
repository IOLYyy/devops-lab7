FROM python:3.12

WORKDIR /app

RUN pip install --no-cache-dir pdm

COPY pyproject.toml pdm.lock README.md ./
COPY src/ ./src/

RUN pdm config python.use_venv false && pdm install --prod --no-editable
ENV PYTHONPATH=/app/__pypackages__/3.12/lib
CMD ["python", "-m", "user_backend"]
