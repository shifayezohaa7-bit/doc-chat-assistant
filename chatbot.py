import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"
SYSTEM_PROMPT = "You are a friendly tutor who explains things simply."

history = []  # the whole conversation so far


def ask_gemini(contents):
    """Send contents to Gemini, retrying up to 3 times if it fails."""
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
            )
            return response.text
        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt < 2:
                print("Trying again in 10 seconds...")
                time.sleep(10)
    return None


print("Chatbot ready. Type 'quit' to exit.")

while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        break

    user_msg = types.Content(role="user", parts=[types.Part(text=user_input)])

    # send the FULL history plus the new message
    reply = ask_gemini(history + [user_msg])

    if reply is None:
        print("Gemini is currently unavailable. Please try later.")
        continue

    print("AI:", reply)

    # save both sides only after a successful reply
    history.append(user_msg)
    history.append(types.Content(role="model", parts=[types.Part(text=reply)]))