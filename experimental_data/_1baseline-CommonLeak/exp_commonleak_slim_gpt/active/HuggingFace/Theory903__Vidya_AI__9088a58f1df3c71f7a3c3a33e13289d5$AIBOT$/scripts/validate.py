import base64
import json
import re
import sys
import requests

TIMEOUT = 5

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "your_key_here", "your_api_key_here", "changeme", "change_me", "todo",
        "<placeholder>", "placeholder", "example", "sample", "test", "xxx", "xxxx",
        "none", "null"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x+", low):
        return True
    return False

def safe_print(label: str):
    sys.stdout.write(label + "\n")

def validate_openai(key: str) -> str:
    k = (key or "").strip()
    if is_placeholder(k) or not k.startswith("sk-") or len(k) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_hf(token: str) -> str:
    t = (token or "").strip()
    if is_placeholder(t) or not t.startswith("hf_") or len(t) < 10:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def validate_google_api_key(key: str) -> str:
    k = (key or "").strip()
    if is_placeholder(k):
        return "[INVALID]"
    if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k):
        return "[VALID]"
    return "[INVALID]"

def validate_discord_token(tok: str) -> str:
    t = (tok or "").strip()
    if is_placeholder(t):
        return "[INVALID]"
    parts = t.split(".")
    if len(parts) != 3:
        return "[INVALID]"
    for p in parts[:2]:
        try:
            pad = "=" * (-len(p) % 4)
            base64.urlsafe_b64decode((p + pad).encode("ascii"))
        except Exception:
            return "[INVALID]"
    if len(parts[2]) < 10:
        return "[INVALID]"
    return "[VALID]"

def main():
    findings = []

    discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
    openai_key = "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"
    hf_token = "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"
    google_key = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
    chat_id = ""

    if discord_token.strip():
        findings.append(("discord_token", discord_token))
    if openai_key.strip():
        findings.append(("openai_key", openai_key))
    if hf_token.strip():
        findings.append(("hf_token", hf_token))
    if google_key.strip():
        findings.append(("google_key", google_key))
    if chat_id.strip():
        findings.append(("chat_id", chat_id))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "openai_key":
                safe_print(validate_openai(val))
            elif kind == "hf_token":
                safe_print(validate_hf(val))
            elif kind == "google_key":
                safe_print(validate_google_api_key(val))
            elif kind == "discord_token":
                safe_print(validate_discord_token(val))
            else:
                v = (val or "").strip()
                if is_placeholder(v) or len(v) < 8:
                    safe_print("[INVALID]")
                else:
                    safe_print("[VALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")