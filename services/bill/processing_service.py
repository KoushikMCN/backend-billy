import json
import os
from typing import Optional
import cv2
from google import genai
from google.genai import types
from dotenv import load_dotenv
import numpy as np
from paddleocr import PaddleOCR
from sqlalchemy import select, update
from infra.database.postgres import SessionLocal
from models import Room
from infra.backblaze.b2 import B2Service
from models.room import BillStatus
from schemas.bill import ParsedBill
from services.bill.prompts import RECEIPT_PARSER_PROMPT
from celery.signals import worker_process_init
from exceptions import RetryableProcessingError

load_dotenv()

ocr: Optional[PaddleOCR] = None

gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

@worker_process_init.connect
def initialize_ocr(**kwargs):
    global ocr

    print("Initializing PaddleOCR in worker process...")

    ocr = PaddleOCR(
        use_angle_cls=True,
        lang="en"
    )

async def process(room_id):
    async with SessionLocal() as db:
        result = await db.execute(
            select(Room).where(Room.id == room_id)
        )
        room = result.scalar_one_or_none()

    if room is None:
        raise ValueError("Room not found")

    if room.bill_image_key is None:
        raise ValueError("No bill image found for this room")

    try:
        contents = B2Service().download_file(room.bill_image_key, "billy-bill-images")
    except Exception as e:
        raise RetryableProcessingError("Failed to download bill image.") from e

    try:
        rows = _extract_ocr_rows(contents)
    except Exception as e:
        raise RetryableProcessingError("OCR processing failed.") from e

    try:
        resp = _process_items(rows)
    except Exception as e:
        raise RetryableProcessingError("Gemini processing failed.") from e

    try:
        async with SessionLocal() as db:
            await db.execute(
                update(Room)
                .where(Room.id == room_id)
                .values(
                    parsed_bill=resp,
                    status=BillStatus.COMPLETED,
                )
            )
            await db.commit()
    except Exception:
        async with SessionLocal() as db:
            try:
                await db.execute(
                    update(Room)
                    .where(Room.id == room_id)
                    .values(status=BillStatus.FAILED)
                )
                await db.commit()
            except Exception:
                await db.rollback()
                raise

        raise

    return resp
# ==============================================
# PRIVATE HELPERs
# ==============================================

def _extract_ocr_rows(contents):
    image = cv2.imdecode(
        np.frombuffer(contents, np.uint8),
        cv2.IMREAD_COLOR
    )
    print("After decoding image...")
    if ocr is None:
        raise ValueError("OCR is not initialized")
    print("Running OCR on image...")
    result = ocr.predict(image)
    print("OCR predict done")
    page = result[0]
    rows = []
    for text, box in zip(
        page["rec_texts"],
        page["dt_polys"]
    ):
        rows.append({
            "text": text,
            "box": box.tolist()
        })
    return rows

def _process_items(rows):
    ocr_data = json.dumps(rows, indent=2)

    config = types.GenerateContentConfig(
        system_instruction=RECEIPT_PARSER_PROMPT,
        response_mime_type="application/json",
        response_schema=ParsedBill
    )
    
    response = gemini_client.models.generate_content(
        model='gemini-2.5-flash',
        contents=f"OCR DATA:\n{ocr_data}",
        config=config
    )

    if response.text is None:
        raise ValueError("No text response from Gemini API")
    
    return json.loads(response.text)