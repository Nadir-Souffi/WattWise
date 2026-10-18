import mimetypes
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

load_dotenv()  # reads the .env file

# Use a flash model name from list_models.py
MODEL = "gemini-3.8-flash"


class ExtractedTranche(BaseModel):
    tranche_number: int
    kwh: float
    unit_price: float


class ExtractedBill(BaseModel):
    invoice_number: str | None
    year: int | None
    quarter: int | None
    invoice_date: str | None
    due_date: str | None
    old_index: float | None
    new_index: float | None
    kwh: float | None
    energy_amount_ht: float | None
    total_payable: float | None
    tranches: list[ExtractedTranche]


PROMPT = """This is an Algerian household electricity and gas bill (French and Arabic).
Extract the ELECTRICITY data only and ignore the gas lines.
Rules:
- Numbers use French formatting (space for thousands, comma for decimals). Return plain numbers.
- Dates must be YYYY-MM-DD.
- energy_amount_ht is the electricity amount before tax.
- total_payable is the total amount to pay for the whole bill.
- tranches: the quantity (kWh) and unit price of each electricity tranche.
- If a value is not clearly visible, return null. Never guess."""

print("Script started")

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    sys.exit("GEMINI_API_KEY not found. Check your .env file in the project root.")

client = genai.Client(api_key=api_key)

image_path = Path(sys.argv[1])
mime_type = mimetypes.guess_type(image_path)[0]
print(f"Sending {image_path.name} ({mime_type}) to {MODEL}...")

response = client.models.generate_content(
    model=MODEL,
    contents=[
        types.Part.from_bytes(data=image_path.read_bytes(), mime_type=mime_type),
        PROMPT,
    ],
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=ExtractedBill,
        temperature=0,
    ),
)

print("Raw answer from the model:")
print(response.text)

bill = ExtractedBill.model_validate_json(response.text)
print("\nParsed result:")
print(bill.model_dump_json(indent=2))

# The self-check we designed earlier
if None not in (bill.old_index, bill.new_index, bill.kwh):
    ok = abs((bill.new_index - bill.old_index) - bill.kwh) <= 0.5
    print("\nIndex check:", "OK" if ok else "MISMATCH, needs review")