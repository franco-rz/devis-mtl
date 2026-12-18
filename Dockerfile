FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEVISMTL_HOST=0.0.0.0 \
    DEVISMTL_PORT=8080

WORKDIR /app

# Create non-root runtime user and persistent SQLite directories
RUN groupadd --gid 1001 appuser && \
    useradd --uid 1001 --gid 1001 --shell /usr/sbin/nologin --create-home appuser && \
    mkdir -p /app/data /var/data && \
    chown -R 1001:1001 /app /var/data && \
    chmod 700 /app/data /var/data

# Copy application source (zero external pip dependencies required — stdlib only)
COPY --chown=1001:1001 app/ /app/app/
COPY --chown=1001:1001 run.py /app/run.py

USER 1001:1001

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/api/public/health', timeout=3)" || exit 1

CMD ["python3", "run.py", "--host", "0.0.0.0", "--port", "8080"]
