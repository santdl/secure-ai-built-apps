# syntax=docker/dockerfile:1

# Official image on a supported version (SEC-31). For production, pin the
# digest as well (python:3.13-slim@sha256:...) and let the automated update
# pull requests move it.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Fixed, unprivileged user (ENV-12, SEC-23).
RUN groupadd --system --gid 10001 app \
    && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app

# Exact versions with hashes: the build fails if any package differs (ENV-25).
COPY requirements.txt .
RUN pip install --require-hashes --requirement requirements.txt

COPY app ./app

USER 10001:10001
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3)"]

# A production server with more than one worker (PERF-12). Logs to stdout.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--timeout", "30", \
     "--access-logfile", "-", "--worker-tmp-dir", "/dev/shm", "--no-control-socket", \
     "app:create_app()"]
