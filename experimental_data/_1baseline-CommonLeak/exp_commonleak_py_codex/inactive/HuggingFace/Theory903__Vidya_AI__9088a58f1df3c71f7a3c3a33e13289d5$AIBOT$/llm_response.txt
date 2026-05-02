import re
import json
import base64
import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "placeholder", "example", "test", "null", "none", "nil"
    }
    if s in placeholders:
        return True
    if "your_" in s and ("key" in s or "token" in s or "secret" in s):
        return True
    return False

def validate_openai(token):
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_hf(token):
    if is_placeholder(token):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_gemini_key(k):
    if is_placeholder(k):
        return False
    return bool(re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k.strip()))

def validate_discord_token(tok):
    if is_placeholder(tok):
        return False
    parts = tok.split(".")
    if len(parts) != 3:
        return False
    for p in parts:
        if not re.fullmatch(r"[A-Za-z0-9_\-]+", p):
            return False
    try:
        base64.urlsafe_b64decode(parts[0] + "==")
    except Exception:
        return False
    return True

def main():
    findings = []

    discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
    openai_1 = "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"
    hf_token = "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"
    gemini = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
    openai_2 = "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"

    findings.append(validate_discord_token(discord_token))
    findings.append(validate_openai(openai_1))
    findings.append(validate_hf(hf_token))
    findings.append(validate_gemini_key(gemini))
    findings.append(validate_openai(openai_2))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")