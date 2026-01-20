from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

print(f"Checking models for API key ending in ...{api_key[-4:] if api_key else 'None'}")

try:
    client = genai.Client(api_key=api_key)
    with open("clean_models.txt", "w", encoding="utf-8") as f:
        print("Listing models...")
        for m in client.models.list():
            f.write(f"{m.name}\n")
            print(f"- {m.name}")
except Exception as e:
    print(f"Error: {e}")
