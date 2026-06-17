import os
from pathlib import Path
from paddleocr import PaddleOCR
from pprint import pprint
from fastapi import APIRouter, UploadFile, File
import cv2
import uuid
import numpy as np
from services.bill.process import process_items
from infra.blackblaze.b2 import B2Service
ocr = PaddleOCR(use_angle_cls=True, lang="en")

router = APIRouter(
    prefix="/bill",
    tags=["bill"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
def read_bill():
    return {"message": "This is the bill endpoint!"}

@router.post("/")
async def create_bill(bill: UploadFile = File(...)):
    contents = await bill.read()
    await bill.seek(0)
    b2_client = B2Service()
    key = b2_client.upload_file(bill, os.getenv("B2_BUCKET_NAME"))
    image = cv2.imdecode(
        np.frombuffer(contents, np.uint8),
        cv2.IMREAD_COLOR
    )
    result = ocr.ocr(image)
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
    response = process_items(rows)
    return {"message": "Processing the bill, add your friends meanwhile!!", "data": response}