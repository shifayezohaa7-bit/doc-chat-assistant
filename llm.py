import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"
WAITS = [10, 35]  # seconds to wait after the 1st and 2nd failure


def ask_gemini(prompt, system_prompt=None):
    """Send a prompt to Gemini, retrying up to 3 times. Returns text or None."""
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(system_instruction=system_prompt),
            )
            return response.text
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {str(e)[:120]}")
            if attempt < 2:
                wait = WAITS[attempt]
                print(f"Trying again in {wait} seconds...")
                time.sleep(wait)
    return None