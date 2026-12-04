import os
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

api_key = os.getenv("SARVAM_API_KEY")
if not api_key:
    raise RuntimeError("SARVAM_API_KEY is missing from environment or .env")

client = SarvamAI(api_subscription_key=api_key)

response = client.chat.completions(
    model="sarvam-105b",
    messages=[
        {
            "role": "system",
            "content": "You are Matsya, a concise coastal safety assistant for Indian fishermen.",
        },
        {
            "role": "user",
            "content": "Give a 1-sentence sea safety tip in English and Hindi.",
        },
    ],
    max_tokens=256,
)

print(response.choices[0].message.content)
