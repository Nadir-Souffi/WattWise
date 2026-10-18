import time

from google import genai
from google.genai import errors, types

from app.core.config import GEMINI_API_KEY, GEMINI_MODEL


class LLMError(Exception):
    """Raised when the language model could not answer."""


def generate_text(prompt: str, system_instruction: str | None = None, max_attempts: int = 4) -> str:
    if not GEMINI_API_KEY:
        raise LLMError("GEMINI_API_KEY is not configured")

    client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=60_000),
    )

    for attempt in range(1, max_attempts + 1):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3,
                ),
            )
            if not response.text:
                raise LLMError("The AI returned an empty answer")
            return response.text.strip()
        except errors.ServerError as e:
            if attempt == max_attempts:
                raise LLMError("The AI service is busy, please try again later") from e
            time.sleep(5 * 2 ** attempt)
        except errors.ClientError as e:
            raise LLMError(f"The AI service rejected the request ({e.code})") from e
        except LLMError:
            raise
        except Exception as e:
            raise LLMError(f"Unexpected error: {type(e).__name__}") from e