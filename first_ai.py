
import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

question = "Explain how CAN bus communication works in a two-wheeler digital instrument cluster. Give a beginner-friendly example."

for attempt in range(3):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=question
        )

        print("\nGemini's Answer:\n")
        print(response.text)
        break

    except Exception as e:
        print(f"Attempt {attempt + 1} failed: {e}")

        if attempt < 2:
            print("Trying again in 10 seconds...")
            time.sleep(10)
        else:
            print("Gemini is currently unavailable. Please try later.")
