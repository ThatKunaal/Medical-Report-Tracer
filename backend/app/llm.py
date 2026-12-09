# llm.py
# Kaam: ek term + retrieved chunks lekar Gemini se plain-language explanation mangna.

from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY, GEMINI_MODEL
from app.prompts import SYSTEM_PROMPT, NOT_FOUND_TEXT, build_user_prompt

_client = None


def _get_client():
    """Gemini client ek baar banata hai aur dobara use karta hai."""
    global _client
    if not GEMINI_API_KEY or GEMINI_API_KEY.startswith("yahan_"):
        raise RuntimeError("GEMINI_API_KEY nahi mili. backend/.env file check karo.")
    if _client is None:
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def explain_term(term, value, unit, reference_range, status, chunks):
    """
    Return: explanation ka text (string).
    Agar chunks khaali hain, to LLM ko bulaye bina seedha 'Not found in sources.' deta hai.
    """
    # Retriever ko kuch nahi mila -> LLM ko bulane ki zaroorat hi nahi
    if not chunks:
        return NOT_FOUND_TEXT

    prompt = build_user_prompt(term, value, unit, reference_range, status, chunks)

    try:
        response = _get_client().models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,   # strict rules
                temperature=0.2,                    # kam creativity = kam galtiyan
                max_output_tokens=1024,
            ),
        )
    except Exception as error:
        raise RuntimeError(f"Gemini call fail hui: {error}") from error

    text = (response.text or "").strip()
    return text if text else NOT_FOUND_TEXT