import re
import base64
import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none", "sample"
    }
    return s in placeholders

def validate_openai(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_hf(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_gemini(key: str) -> str:
    if is_placeholder(key):
        return "[INVALID]"
    return "[VALID]" if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key.strip()) else "[INVALID]"

def validate_discord_like_token(tok: str) -> str:
    if is_placeholder(tok):
        return "[INVALID]"
    parts = tok.strip().split(".")
    if len(parts) != 3:
        return "[INVALID]"
    try:
        base64.urlsafe_b64decode(parts[0] + "==")
        return "[VALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []

        discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
        api_key = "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"
        hf_token = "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"
        google_key = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
        openai_key = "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"

        findings.append(validate_discord_like_token(discord_token))
        findings.append(validate_openai(api_key))
        findings.append(validate_hf(hf_token))
        findings.append(validate_gemini(google_key))
        findings.append(validate_openai(openai_key))

        if findings:
            for f in findings:
                print(f)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")