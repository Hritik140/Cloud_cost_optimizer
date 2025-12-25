"""
llm_utils.py
Wrapper to call Hugging Face Router Chat API and enforce JSON responses.
"""

import os
import time
import json
import re
import requests
from dotenv import load_dotenv

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")
HF_MODEL = os.getenv("HF_MODEL", "meta-llama/Meta-Llama-3-8B-Instruct")
API_URL = "https://router.huggingface.co/v1/chat/completions"

HEADERS = {
    "Authorization": f"Bearer {HF_API_KEY}",
    "Content-Type": "application/json",
}

DEFAULT_RETRIES = 3
RETRY_DELAY = 1.5


class LLMError(Exception):
    pass


# -------------------------------------------------
# JSON CLEANER
# -------------------------------------------------

def safe_json_load(content: str):
    """
    Cleans and parses LLM JSON output.
    ALWAYS returns dict or list.
    NEVER returns None.
    """

    if not content or not isinstance(content, str):
        raise LLMError("Empty or invalid LLM response")

    # Remove code fences
    if content.startswith("```"):
        content = "\n".join(content.splitlines()[1:-1])

    content = content.strip()

    # Remove text before first JSON token
    idxs = [i for i in (content.find("{"), content.find("[")) if i != -1]
    if idxs:
        content = content[min(idxs):]

    # ---------- STRICT PARSE ----------
    try:
        parsed = json.loads(content)

        # JSON returned as escaped string
        if isinstance(parsed, str) and parsed.strip().startswith(("{", "[")):
            parsed = json.loads(parsed.strip())

        return parsed

    except json.JSONDecodeError:
        pass

    # ---------- FRAGMENTED OBJECT RECOVERY ----------
    objects = re.split(r"\}\s*,?\s*\{|\n+", content)
    cleaned = []

    for i, obj in enumerate(objects):
        obj = obj.strip()
        if not obj:
            continue

        if not obj.startswith("{"):
            obj = "{" + obj
        if not obj.endswith("}"):
            obj = obj + "}"

        obj = re.sub(r",\s*([}])", r"\1", obj)

        try:
            cleaned.append(json.loads(obj))
        except json.JSONDecodeError as e:
            print(f"Skipping invalid object {i}: {e}")

    if cleaned:
        return cleaned

    raise LLMError("Unable to parse valid JSON from LLM output")


# -------------------------------------------------
# LLM CALLER
# -------------------------------------------------

def ask_llm_json(
    prompt: str,
    max_tokens: int = 2000,
    max_retries: int = DEFAULT_RETRIES,
    timeout: int = 60,
):
    """
    Ask the LLM to return JSON ONLY.
    ALWAYS returns dict or list.
    """

    if not HF_API_KEY:
        raise LLMError("HF_API_KEY not found in environment")

    payload = {
        "model": HF_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a strict JSON API. "
                    "Return ONLY valid JSON. "
                    "No markdown. No explanations. "
                    "JSON must be an object or array."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.0,
        "max_tokens": max_tokens,
    }

    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.post(
                API_URL,
                headers=HEADERS,
                json=payload,
                timeout=timeout,
            )
        except Exception as e:
            if attempt == max_retries:
                raise LLMError(f"LLM request failed: {e}")
            time.sleep(RETRY_DELAY)
            continue

        print(f"\n--- LLM RESPONSE (status {resp.status_code}) attempt {attempt} ---")
        print(resp.text[:3000])
        print("\n--- END RAW ---\n")

        if resp.status_code != 200:
            if attempt == max_retries:
                raise LLMError(f"LLM API error {resp.status_code}: {resp.text}")
            time.sleep(RETRY_DELAY)
            continue

        try:
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            result = safe_json_load(content)

            # 🔒 FINAL NORMALIZATION (CRITICAL)
            if result is None:
                raise LLMError("Parsed JSON is None")

            # Unwrap single-item arrays
            if isinstance(result, list) and len(result) == 1:
                result = result[0]

            # Convert nulls safely
            if isinstance(result, dict):
                for k, v in list(result.items()):
                    if v is None:
                        result[k] = [] if k.endswith("s") else {}

            return result

        except Exception as e:
            if attempt == max_retries:
                raise LLMError(f"Failed to parse JSON from LLM: {e}")
            time.sleep(RETRY_DELAY)

    raise LLMError("Unexpected LLM failure")
