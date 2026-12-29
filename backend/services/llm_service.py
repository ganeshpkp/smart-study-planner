
import os
from core.ai_usage_limiter import check_ai_usage
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def generate_response(prompt: str) -> str:

    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv("GEMINI_MODEL")

    if not api_key:
        raise ValueError("Gemini API key is missing")

    if not model_name:
        raise ValueError("Gemini model name is missing")

    print("Initializing Gemini client...", flush=True)

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=120000)
    )

    print("Using model:", model_name, flush=True)

    # Check AI usage limit before calling Gemini
    check_ai_usage()

    print("Sending request to Gemini...", flush=True)

    response = client.models.generate_content(
        model=model_name,
        contents=prompt
    )

    print("Response received!", flush=True)

    if not response.text:
        raise RuntimeError("Gemini returned no text")

    return response.text


if __name__ == "__main__":

    try:
        prompt = input("Enter your prompt: ")

        result = generate_response(prompt)

        print("\nGemini Response:\n")
        print(result)

    except Exception as e:
        print("\nError:", type(e).__name__)
        print(str(e))
