import re
import base64
import json
import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'")
    low = s.lower()
    placeholders = {
        "", "xxx", "xxxx", "your_key_here", "changeme", "todo",
        "<placeholder>", "example", "test", "null", "none", "apikey",
        "api_key", "token", "password"
    }
    return low in placeholders or "your_" in low or "example" in low

def validate_openai(token: str) -> str:
    token = token.strip()
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"sk-[A-Za-z0-9_-]{20,}", token):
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
    token = token.strip()
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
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

def validate_gemini_key(key: str) -> str:
    key = key.strip()
    if is_placeholder(key):
        return "[INVALID]"
    return "[VALID]" if re.fullmatch(r"AIza[0-9A-Za-z_\-]{35}", key) else "[INVALID]"

def validate_discord_like_token(token: str) -> str:
    token = token.strip()
    if is_placeholder(token):
        return "[INVALID]"
    parts = token.split(".")
    if len(parts) != 3:
        return "[INVALID]"
    try:
        for p in parts:
            pad = "=" * ((4 - len(p) % 4) % 4)
            base64.urlsafe_b64decode((p + pad).encode())
        return "[VALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []
    try:
        discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
        api_key_openai = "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"
        hf_token = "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"
        google_key = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
        openai_key_dup = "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"

        findings = [
            ("discord", discord_token),
            ("openai", api_key_openai),
            ("hf", hf_token),
            ("google", google_key),
            ("openai", openai_key_dup),
        ]

        for t, v in findings:
            if t == "discord":
                results.append(validate_discord_like_token(v))
            elif t == "openai":
                results.append(validate_openai(v))
            elif t == "hf":
                results.append(validate_hf(v))
            elif t == "google":
                results.append(validate_gemini_key(v))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        if not results:
            print("[NOT_FOUND]")
        else:
            for _ in results:
                print("[INVALID]")

if __name__ == "__main__":
    main()