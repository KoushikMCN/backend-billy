import json
import cv2
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
import numpy as np
from paddleocr import PaddleOCR
from sqlalchemy.ext.asyncio import AsyncSession
from models import Room
from schemas.room import RoomResponse, CreateRoomResponse
from schemas.bill import ParsedBill
from infra.backblaze.b2 import B2Service
from services.bill.prompts import RECEIPT_PARSER_PROMPT

load_dotenv()

ocr = PaddleOCR(use_angle_cls=True, lang="en")

gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

class BillService:

    async def create_bill(self, bill, name, db: AsyncSession):
        contents = await bill.read()
        await bill.seek(0)
        key = B2Service().upload_file(bill, os.getenv("B2_BUCKET_NAME"))
        room = Room(
            bill_image_key = key,
            name= name
        )
        db.add(room)
        await db.commit()
        await db.refresh(room)
        rows = self._extract_ocr_rows(contents)
        resp = self._process_items(rows)
        parsed_bill = ParsedBill.model_validate(resp)
        room_resp = RoomResponse.model_validate(room)
        response = CreateRoomResponse(
            message="Room Created Successfully",
            room=room_resp,
            parsed_bill=parsed_bill
        )
        return response


    # ==============================================
    # PRIVATE HELPERs
    # ==============================================

    def _extract_ocr_rows(self, contents):
        image = cv2.imdecode(
            np.frombuffer(contents, np.uint8),
            cv2.IMREAD_COLOR
        )
        result = ocr.predict(image)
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

    def _process_items(self, rows):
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
