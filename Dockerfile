FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt ./
COPY evidence/requirements.txt ./evidence/requirements.txt
RUN uv pip install --system --no-cache -r requirements.txt

COPY . .

RUN groupadd --system bounty \
    && useradd --system --gid bounty --home-dir /app --shell /usr/sbin/nologin bounty \
    && mkdir -p /app/.local /app/.scratch /data \
    && chown -R bounty:bounty /app /data

USER bounty

EXPOSE 8519 8521

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8519/health', timeout=3).read()"

CMD ["python", "desk.py", "--host", "0.0.0.0", "--port", "8519"]
