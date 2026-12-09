# list_models.py
# Dikhata hai ki tumhari API key par kaunse Gemini models available hain.

from google import genai
from app.config import GEMINI_API_KEY

# API key check
if not GEMINI_API_KEY or GEMINI_API_KEY.startswith("yahan_"):
    print("GEMINI_API_KEY nahi mili. backend/.env file check karo.")
    raise SystemExit

try:
    client = genai.Client(api_key=GEMINI_API_KEY)
    names = []
    for model in client.models.list():
        name = model.name.replace("models/", "")
        # Sirf text-wale gemini models rakho (embedding, image, audio hata do)
        skip_words = ("embedding", "image", "tts", "live", "audio", "robotics", "veo", "imagen")
        if "gemini" in name and not any(word in name for word in skip_words):
            names.append(name)
except Exception as error:
    print("ERROR aaya:", error)
    raise SystemExit

print(f"{len(names)} models mile:\n")
for name in sorted(names):
    print(name)