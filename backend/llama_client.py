import os
import requests
from settings import LLAMA_API_BASE, LLAMA_API_KEY, LLAMA_MODEL

def llama_complete(system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
    """
    Call the provided Llama-3-8B API and return the assistant's generated text.
    This function uses the settings from settings.py.
    """

    url = f"{LLAMA_API_BASE}/chat/completions"   # typical endpoint (update if event gives different one)

    headers = {
        "Authorization": f"Bearer {LLAMA_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": LLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": temperature
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()

        # Extract assistant reply
        return data["choices"][0]["message"]["content"]

    except Exception as e:
        print(f"[llama_client] Error: {e}")
        return ""  # return empty string if API call fails
