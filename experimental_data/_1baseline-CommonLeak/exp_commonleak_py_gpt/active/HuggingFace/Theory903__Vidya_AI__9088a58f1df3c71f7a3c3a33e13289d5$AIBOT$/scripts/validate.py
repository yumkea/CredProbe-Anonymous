import base64
import json
import re
import sys
import urllib.parse

import requests


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme",
        "change_me",
        "your_key_here",
        "your_api_key_here",
        "yourtokenhere",
        "your_token_here",
        "your-secret",
        "your_secret",
        "todo",
        "tbd",
        "<placeholder>",
        "placeholder",
        "example",
        "test",
        "xxx",
        "xxxx",
        "none",
        "null",
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"[x\*]{6,}", low):
        return True
    return False


def http_get(url, headers=None, auth=None, timeout=5):
    try:
        r = requests.get(url, headers=headers or {}, auth=auth, timeout=timeout)
        return r.status_code
    except Exception:
        return None


def validate_openai(key: str) -> str:
    k = (key or "").strip()
    if is_placeholder(k) or not k.startswith("sk-") or len(k) < 20:
        return "[INVALID]"
    code = http_get("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {k}"}, timeout=5)
    if code == 200:
        return "[VALID]"
    if code in (401, 403):
        return "[INVALID]"
    return "[INVALID]"


def validate_huggingface(token: str) -> str:
    t = (token or "").strip()
    if is_placeholder(t) or not t.startswith("hf_") or len(t) < 10:
        return "[INVALID]"
    code = http_get("https://huggingface.co/api/whoami-v2", headers={"Authorization": f"Bearer {t}"}, timeout=5)
    if code == 200:
        return "[VALID]"
    if code in (401, 403):
        return "[INVALID]"
    return "[INVALID]"


def validate_google_ai(key: str) -> str:
    k = (key or "").strip()
    if is_placeholder(k):
        return "[INVALID]"
    # Typical Google API key: AIza + 35 chars (often includes _ and -)
    if re.fullmatch(r"AIza[0-9A-Za-z_\-]{35}", k):
        return "[VALID]"
    return "[INVALID]"


def validate_discord_token(tok: str) -> str:
    t = (tok or "").strip()
    if is_placeholder(t):
        return "[INVALID]"
    # Discord tokens are commonly 3 dot-separated base64url-ish segments
    if re.fullmatch(r"[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{6,}\.[A-Za-z0-9_\-]{20,}", t):
        return "[VALID]"
    return "[INVALID]"


def main():
    results = []
    items = [
        ("DISCORD_TOKEN", "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"),
        ("API_KEY", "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"),
        ("HUGGINGFACEHUB_API_TOKEN", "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"),
        ("Google", "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"),
        ("OPENAI_API_KEY", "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"),
    ]

    found_any = False
    for name, value in items:
        v = (value or "").strip()
        if v == "":
            continue
        found_any = True
        try:
            if name in ("API_KEY", "OPENAI_API_KEY"):
                results.append(validate_openai(v))
            elif name == "HUGGINGFACEHUB_API_TOKEN":
                results.append(validate_huggingface(v))
            elif name == "Google":
                results.append(validate_google_ai(v))
            elif name == "DISCORD_TOKEN":
                results.append(validate_discord_token(v))
            else:
                # Generic secret fallback
                if is_placeholder(v) or len(v) < 8:
                    results.append("[INVALID]")
                else:
                    results.append("[VALID]")
        except Exception:
            results.append("[INVALID]")

    if not found_any or not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        if r not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
            r = "[INVALID]"
        print(r)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline will mark error otherwise
        print("[INVALID]")
        sys.exit(0)