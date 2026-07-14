import os

from celery import Celery
from dotenv import load_dotenv

load_dotenv()

celery_app = Celery(
    "billy",
    broker=os.getenv("CELERY_BROKER_URL"),
    include=["workers.task"],
)

celery_app.conf.update(
    worker_enable_remote_control=False,
)