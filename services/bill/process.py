import json
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
load_dotenv()
def process_items(rows):
    ocr_data = json.dumps(rows, indent=2)
    
    # Initialize the client (it automatically picks up GEMINI_API_KEY from your environment)
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    # 1. Define the system instructions (Rules and Schema only)
    system_prompt = """You are an expert receipt parser.

    Your task is to convert OCR output from a restaurant bill into structured JSON.
    The OCR output is provided as a list of text lines with their bounding boxes.

    Rules:

    1. Extract the restaurant name.

    2. Extract every purchased item.

    3. For each item extract:
    - name
    - quantity
    - rate (price per unit)
    - price (final amount for that line item)
    - tax

    4. Tax handling:
    - If a tax amount or tax percentage can be associated with a specific item or section, include it inside the item's tax field.
    - Tax may include GST, CGST, SGST, VAT, Service Tax, etc.
    - If multiple sections exist in the receipt and different sections have different tax rates, assign the correct tax information to items belonging to that section.
    - If tax is common for all items, you can set item.tax to null and populate the bill_tax field.

    5. Extract service charge if present.

    6. Extract the final payable amount.

    7. Ignore:
    - Bill number
    - Table number
    - Waiter name
    - Session
    - Phone numbers
    - Address
    - Thank you messages
    - FSSAI numbers
    - GSTIN numbers

    8. Do not invent values.
    - Use null if information cannot be determined confidently.

    9. Return ONLY valid JSON.
    - No markdown.
    - No explanations.
    - No thinking.
    - No text before or after the JSON.

    Expected schema:

    {{
    "restaurant_name": "string",
    "items": [
        {{
        "name": "string",
        "quantity": number | null,
        "rate": number | null,
        "price": number | null,
        "tax": {{
            "gst": number | null,
            "cgst": number | null,
            "sgst": number | null
        }} | null
        }}
    ],
    "bill_tax": {{
        "gst": number | null,
        "cgst": number | null,
        "sgst": number | null
    }} | null,
    "service_charge": number | null,
    "total_amount": number | null
    }}"""

    # 2. Configure the Gemini client using the correct new SDK types structure
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        response_mime_type="application/json"
    )
    
    # 3. Request content generation via the client instance
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=f"OCR DATA:\n{ocr_data}",
        config=config
    )
    
    print(response.text)
    return response.text
