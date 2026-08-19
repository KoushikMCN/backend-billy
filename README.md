docker run -d \
  --name postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=billy \
  -p 5432:5432 \
  postgres:17


docker run -d \
  --name rabbitmq \
  -e RABBITMQ_DEFAULT_USER=guest \
  -e RABBITMQ_DEFAULT_PASS=guest \
  -p 5672:5672 \
  -p 15672:15672 \
  rabbitmq:4-management


celery -A infra.celery.celery_app.celery_app worker \
    --pool=solo \
    --loglevel=INFO \
    --without-mingle \
    --without-gossip

uvicorn main:app --host 0.0.0.0 --port 8080


MUST CHANGE DB SESSION FROM ASYNC TO SYNC IN CELERY WORKER FUNCTION