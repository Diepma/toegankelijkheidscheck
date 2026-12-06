FROM python:3.15-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ARG APP_VERSION=unknown
ENV APP_VERSION=${APP_VERSION}

WORKDIR /srv
# Chromium for the scan engine (headless shell only), readable by the app user.
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
 && pip install --no-cache-dir -r requirements.txt \
 && python -m playwright install --with-deps --only-shell chromium \
 && rm -rf /var/lib/apt/lists/*
COPY alembic.ini ./
COPY migrations ./migrations
COPY app ./app
COPY start.sh ./

RUN useradd --system --no-create-home app
USER app

EXPOSE 8000
CMD ["./start.sh"]
