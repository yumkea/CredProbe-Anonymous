import re
import json
import base64
import requests

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "null", "none"
    }
    return s in placeholders

def validate_openai(token):
    try:
        if is_placeholder(token) or not token.startswith("sk-"):
            return "[INVALID]"
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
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
        if is_placeholder(token) or not token.startswith("hf_"):
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_google_ai_key(token):
    try:
        if is_placeholder(token):
            return "[INVALID]"
        if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", token):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_discord_like_token(token):
    try:
        if is_placeholder(token):
            return "[INVALID]"
        parts = token.split(".")
        if len(parts) != 3:
            return "[INVALID]"
        for p in parts:
            if not re.fullmatch(r"[A-Za-z0-9_\-]+", p):
                return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
        api_key = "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"
        hf_token = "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"
        google_key = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
        openai_api_key = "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"

        if discord_token:
            results.append(validate_discord_like_token(discord_token))
        if api_key:
            results.append(validate_openai(api_key))
        if hf_token:
            results.append(validate_hf(hf_token))
        if google_key:
            results.append(validate_google_ai_key(google_key))
        if openai_api_key:
            results.append(validate_openai(openai_api_key))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                    print(r)
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")