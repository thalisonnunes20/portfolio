FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends nginx \
    && rm -rf /var/lib/apt/lists/* \
    && rm -f /etc/nginx/sites-enabled/default

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN sed -i 's/\r$//' /app/docker/entrypoint.sh /app/docker/nginx.conf \
    && cp /app/docker/nginx.conf /etc/nginx/conf.d/default.conf \
    && nginx -t \
    && chmod +x /app/docker/entrypoint.sh \
    && python manage.py collectstatic --noinput --ignore images

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1/healthz', timeout=3)" || exit 1

ENTRYPOINT ["/app/docker/entrypoint.sh"]
