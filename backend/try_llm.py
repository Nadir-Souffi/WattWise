import sys

from google import genai
from google.genai import types

from app.core.config import GEMINI_API_KEY, GEMINI_MODEL

models = sys.argv[1:] or [GEMINI_MODEL]
client = genai.Client(api_key=GEMINI_API_KEY, http_options=types.HttpOptions(timeout=30_000))

for model in models:
    try:
        reply = client.models.generate_content(model=model, contents="Reply with the single word: ready")
        print(f"{model}: OK -> {reply.text.strip()}")
    except Exception as e:
        print(f"{model}: {type(e).__name__}: {str(e)[:200]}")