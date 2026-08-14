from infra.celery.celery_app import celery_app
from services.bill.processing_service import process, _mark_failed
import asyncio
from exceptions import RetryableProcessingError


@celery_app.task(
    bind=True,
    autoretry_for=RetryableProcessingError,
    retry_backoff=True,
    retry_backoff_max=300,
    retry_jitter=True,
    max_retries=3,
    soft_time_limit=90,
    time_limit=110,
)
def process_bill(self, room_id: str):
    print(f"Processing room {room_id}")
    try:
        asyncio.run(process(room_id))
    except RetryableProcessingError:
        if self.request.retries >= self.max_retries:
            asyncio.run(_mark_failed(room_id))
        raise