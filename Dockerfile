
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update && apt-get install -y --no-install-recommends nodejs npm \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY mcp_config.json /app/mcp_config.json
COPY entrypoint.py /app/entrypoint.py
COPY memory_server.py /app/memory_server.py

RUN pip install --no-cache-dir .

CMD ["python", "/app/entrypoint.py"]
