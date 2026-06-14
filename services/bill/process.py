from ollama import chat
import json

print("process.py file")
def process_items(rows):
    ocr_data = json.dumps(rows, indent=2)
    prompt = f"""
    You are an expert receipt parser.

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
    }}

    OCR DATA:

{ocr_data}
    """
    print(ocr_data)

    # print(prompt)
    response = chat(
        model="qwen3:14b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    print(response)
    print(response.message.content)
    return response.message.content