import re
import base64
import json
import requests

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none", "apikey",
        "api_key", "token", "password", "your_api_key_here"
    }
    return s in placeholders

def validate_openai(token):
    try:
        if not re.fullmatch(r"sk-[A-Za-z0-9]{20,}", token.strip()):
            return "[INVALID]"
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token.strip()}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_hf(token):
    try:
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token.strip()):
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token.strip()}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_gemini_api_key(key):
    try:
        k = key.strip()
        if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_discord_like_token(token):
    try:
        t = token.strip()
        parts = t.split(".")
        if len(parts) != 3:
            return "[INVALID]"
        for p in parts:
            if not re.fullmatch(r"[A-Za-z0-9_\-]+", p):
                return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []
    try:
        discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
        api_key = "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"
        hf_token = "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"
        google_key = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
        openai_key = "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"

        if not is_placeholder(discord_token):
            results.append(validate_discord_like_token(discord_token))
        if not is_placeholder(api_key):
            results.append(validate_openai(api_key))
        if not is_placeholder(hf_token):
            results.append(validate_hf(hf_token))
        if not is_placeholder(google_key):
            results.append(validate_gemini_api_key(google_key))
        if not is_placeholder(openai_key):
            results.append(validate_openai(openai_key))

        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")