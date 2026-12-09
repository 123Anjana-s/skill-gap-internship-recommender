import os
import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GEMINI_API_KEY")
if not key:
    raise SystemExit("GEMINI_API_KEY is missing in .env")

headers = {"x-goog-api-key": key, "Content-Type": "application/json"}
body = {"contents": [{"parts": [{"text": "Reply with the single word OK."}]}]}

CANDIDATES = [
    "gemini-2.5-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
    "gemini-3.5-flash",
]

working = None
for model in CANDIDATES:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    print(f"Trying {model} ...", end=" ", flush=True)
    try:
        r = requests.post(url, headers=headers, json=body, timeout=30)
    except requests.exceptions.RequestException:
        print("no answer in 30 seconds (busy or slow)")
        continue

    if r.status_code == 200:
        try:
            answer = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        except (KeyError, IndexError, ValueError):
            answer = "(could not read the answer)"
        print("works. Answer:", answer)
        working = model
        break
    print("status", r.status_code)

if working:
    print(f"\nPut this line in .env:\nGEMINI_MODEL={working}")
else:
    print("\nNone worked right now. Wait 10 minutes and run this again.")