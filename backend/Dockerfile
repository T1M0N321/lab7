FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir pdm

COPY pyproject.toml pdm.lock README.md ./
RUN iconv -f CP1251 -t UTF-8 README.md -o README.md
COPY src ./src

RUN pdm install --prod && pip install --no-cache-dir --target=/app/.venv/lib/python3.12/site-packages "psycopg[binary]"

CMD ["pdm", "run", "python3", "-m", "user_backend"]
