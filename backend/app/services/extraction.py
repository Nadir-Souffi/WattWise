import time

from google import genai
from google.genai import errors, types

from app.core.config import GEMINI_API_KEY, GEMINI_MODEL
from app.schemas.extraction import ExtractedBill

PROMPT = """This is an Algerian household electricity and gas bill (French and Arabic).
Extract the ELECTRICITY data only and ignore the gas lines.
Rules:
- Numbers use French formatting (space for thousands, comma for decimals). Return plain numbers.
- Dates must be YYYY-MM-DD.
- energy_amount_ht is the electricity amount before tax.
- total_payable is the "Net à payer TTC" amount (excluding the "Timbre" stamp duty for cash payment).
- tranches: the quantity (kWh) and unit price of each electricity tranche.
- If a value is not clearly visible, return null. Never guess."""


class ExtractionError(Exception):
    """Raised when the AI service could not read the bill."""


def extract_bill(image_bytes: bytes, mime_type: str, max_attempts: int = 4) -> ExtractedBill:
    if not GEMINI_API_KEY:
        raise ExtractionError("GEMINI_API_KEY is not configured")

    client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=60_000),  # give up after 60 s (value in milliseconds)
    )
    print(f"[extraction] sending {len(image_bytes) / 1024:.0f} KB to {GEMINI_MODEL}")

    for attempt in range(1, max_attempts + 1):
        started = time.time()
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=[types.Part.from_bytes(data=image_bytes, mime_type=mime_type), PROMPT],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ExtractedBill,
                    temperature=0,
                ),
            )
            print(f"[extraction] answered in {time.time() - started:.1f}s")
            return ExtractedBill.model_validate_json(response.text)
        except errors.ServerError as e:
            print(f"[extraction] attempt {attempt}/{max_attempts} failed after "
                  f"{time.time() - started:.1f}s: server error {e.code}")
            if attempt == max_attempts:
                raise ExtractionError("The AI service is busy, please try again later") from e
            wait = 5 * 2 ** attempt
            print(f"[extraction] retrying in {wait}s...")
            time.sleep(wait)
        except errors.ClientError as e:
            raise ExtractionError(f"The AI service rejected the request ({e.code})") from e
        except ValueError as e:  # includes pydantic validation errors
            raise ExtractionError("The AI returned an unreadable answer") from e
        except Exception as e:  # for example a network timeout
            raise ExtractionError(f"Unexpected error: {type(e).__name__}") from e