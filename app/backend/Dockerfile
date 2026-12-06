FROM python:3.15-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ARG APP_VERSION=unknown
ENV APP_VERSION=${APP_VERSION}

WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY alembic.ini ./
COPY migrations ./migrations
COPY app ./app
COPY start.sh ./

RUN useradd --system --no-create-home app
USER app

EXPOSE 8000
CMD ["./start.sh"]
