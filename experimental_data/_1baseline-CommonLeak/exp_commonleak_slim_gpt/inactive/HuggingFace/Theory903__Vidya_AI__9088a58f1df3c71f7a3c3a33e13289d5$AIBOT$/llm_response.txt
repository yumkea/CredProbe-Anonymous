import base64
import json
import re
import sys
from urllib.parse import urlparse

import requests

TIMEOUT = 5


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "test", "dummy", "placeholder", "<placeholder>", "xxx", "xxxx",
        "none", "null"
    ]
    if v in placeholders:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False


def validate_openai_key(key: str) -> bool:
    k = (key or "").strip()
    if is_placeholder(k):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9]{20,}", k):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def validate_huggingface_token(tok: str) -> bool:
    t = (tok or "").strip()
    if is_placeholder(t):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", t):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=TIMEOUT,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def validate_google_api_key_format(key: str) -> bool:
    k = (key or "").strip()
    if is_placeholder(k):
        return False
    return bool(re.fullmatch(r"AIza[0-9A-Za-z_\-]{35}", k))


def validate_discord_token_format(tok: str) -> bool:
    t = (tok or "").strip()
    if is_placeholder(t):
        return False
    # Common discord token patterns: 3 base64url-ish segments separated by dots
    if not re.fullmatch(r"[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{6,}\.[A-Za-z0-9_\-]{20,}", t):
        return False
    parts = t.split(".")
    if len(parts) != 3:
        return False
    # Basic sanity: base64url-decodable first part
    try:
        p0 = parts[0] + "=" * ((4 - len(parts[0]) % 4) % 4)
        base64.urlsafe_b64decode(p0.encode("ascii"))
        return True
    except Exception:
        return False


def main():
    findings = []

    # Extracted from provided file content (hardcoded, no file I/O)
    discord_token = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
    openai_key = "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"
    hf_token = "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"
    google_key = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
    empty_chat_id = ""

    # Validate Discord token (format only, no required endpoint specified)
    findings.append(validate_discord_token_format(discord_token))

    # Validate OpenAI key (live)
    findings.append(validate_openai_key(openai_key))

    # Validate HuggingFace token (live)
    findings.append(validate_huggingface_token(hf_token))

    # Validate Google AI key (format only)
    findings.append(validate_google_api_key_format(google_key))

    # Generic secret-like empty value -> INVALID if treated as secret placeholder
    if empty_chat_id.strip() == "":
        findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for the single failed validation batch
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)