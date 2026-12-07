FROM python:3.12-slim-bookworm

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential default-libmysqlclient-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*

COPY requirements*.txt ./
RUN python -m pip install -r requirements-railway.txt
COPY src/ ./src/
RUN DEBUG=True DB_ENGINE=sqlite python src/backend/manage.py collectstatic --noinput

CMD ["sh", "-c", "python src/backend/manage.py migrate --noinput && if [ -n \"$DEMO_PASSWORD\" ]; then python src/backend/manage.py popular_demo || echo popular_demo-falhou; fi && exec gunicorn --chdir src/backend reelbase.wsgi:application --bind 0.0.0.0:${PORT:-8000}"]
