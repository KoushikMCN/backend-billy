from infra.celery.celery_app import celery_app
from services.bill.processing_service import process
import asyncio
from paddleocr import PaddleOCR
import cv2


@celery_app.task(
    bind=True,
    autoretry_for=Exception,
    retry_backoff=True,
    retry_backoff_max=300,
    retry_jitter=True,
    max_retries=3,
)
def process_bill(room_id: str):
    print(f"Processing room {room_id}")
    asyncio.run(process(room_id))