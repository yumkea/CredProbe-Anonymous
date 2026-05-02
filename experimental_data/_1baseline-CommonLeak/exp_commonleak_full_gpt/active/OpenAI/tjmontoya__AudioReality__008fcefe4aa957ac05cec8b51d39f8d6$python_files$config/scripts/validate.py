import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"", "null", "none"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "your_token", "your_secret",
        "placeholder", "<placeholder>", "example", "test", "todo", "xxx", "xxxxx", "redacted"
    ]
    return any(p in v for p in placeholders)

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or not key.startswith("sk-") or len(key) < 20 or is_placeholder(key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_gemini_key_format(key: str) -> bool:
    if not isinstance(key, str) or is_placeholder(key):
        return False
    # Common Google API key format: AIza + 35 chars from [A-Za-z0-9_-]
    return bool(re.fullmatch(r"AIza[0-9A-Za-z_\-]{35}", key))

def validate_generic_secret(val: str) -> bool:
    if not isinstance(val, str):
        return False
    v = val.strip()
    if len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    # must have some variety (avoid plain words)
    classes = 0
    classes += 1 if re.search(r"[A-Z]", v) else 0
    classes += 1 if re.search(r"[a-z]", v) else 0
    classes += 1 if re.search(r"\d", v) else 0
    classes += 1 if re.search(r"[^A-Za-z0-9]", v) else 0
    return classes >= 2

def main():
    results = []

    # Embedded values from provided file content
    gpt_api_key = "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"
    clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
    streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

    # Detect/validate OpenAI token
    if re.match(r"^sk-[A-Za-z0-9_\-]{10,}$", gpt_api_key or ""):
        try:
            results.append("[VALID]" if validate_openai_key(gpt_api_key) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # Detect/validate Google (Gemini/Google AI) key format
    if (streetview_api_key or "").startswith("AIza"):
        try:
            results.append("[VALID]" if validate_gemini_key_format(streetview_api_key) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    # Detect/validate generic api_key-looking value
    # 40 hex chars often used for API keys
    if re.fullmatch(r"[0-9a-f]{40}", (clp_int_api_key or "").strip(), flags=re.IGNORECASE):
        try:
            results.append("[VALID]" if validate_generic_secret(clp_int_api_key) else "[INVALID]")
        except Exception:
            results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for line in results:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding (but if none, still should not say NOT_FOUND incorrectly)
        # As a safe fallback, output INVALID.
        print("[INVALID]")