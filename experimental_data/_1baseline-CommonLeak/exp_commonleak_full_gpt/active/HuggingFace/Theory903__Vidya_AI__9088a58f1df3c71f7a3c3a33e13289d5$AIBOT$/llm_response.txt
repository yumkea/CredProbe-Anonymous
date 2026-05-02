import base64
import json
import re
import sys
from urllib.parse import urlparse

import requests


def safe_print(label):
    sys.stdout.write(label + "\n")


PLACEHOLDER_RE = re.compile(
    r"^(?:x+|todo|tbd|changeme|change_me|your[_-]?(?:api[_-]?key|token|secret|password|key)[_-]?(?:here)?|"
    r"<placeholder>|placeholder|example|test|null|none)?$",
    re.IGNORECASE,
)


def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if not v:
        return True
    if PLACEHOLDER_RE.match(v):
        return True
    if v.lower() in {"", " ", "na", "n/a"}:
        return True
    return False


def validate_openai_key(key: str) -> str:
    try:
        k = key.strip()
        if is_placeholder(k):
            return "[INVALID]"
        if not k.startswith("sk-") or len(k) < 20:
            return "[INVALID]"
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_huggingface_token(tok: str) -> str:
    try:
        t = tok.strip()
        if is_placeholder(t):
            return "[INVALID]"
        if not t.startswith("hf_") or len(t) < 10:
            return "[INVALID]"
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {t}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_google_aiza_key(k: str) -> str:
    try:
        v = k.strip()
        if is_placeholder(v):
            return "[INVALID]"
        # Common Google API key pattern: AIza[0-9A-Za-z\-_]{35}
        if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", v):
            return "[VALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_discord_token(tok: str) -> str:
    try:
        t = tok.strip()
        if is_placeholder(t):
            return "[INVALID]"
        # Discord bot/user tokens are typically 3 base64url-ish parts separated by dots
        parts = t.split(".")
        if len(parts) != 3:
            return "[INVALID]"
        for p in parts:
            if not re.fullmatch(r"[A-Za-z0-9_\-]+", p):
                return "[INVALID]"
        # Basic sanity: first part decodes to an integer user/bot id often
        def b64url_decode(s):
            pad = "=" * ((4 - len(s) % 4) % 4)
            return base64.urlsafe_b64decode(s + pad)

        try:
            _ = b64url_decode(parts[0])
            _ = b64url_decode(parts[1])
        except Exception:
            return "[INVALID]"
        return "[VALID]"
    except Exception:
        return "[INVALID]"


def main():
    detections = []

    # Embedded values from the provided file content
    DISCORD_TOKEN = "MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc"
    OPENAI_KEY_1 = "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"
    HF_TOKEN = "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"
    GOOGLE_KEY = "AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk"
    OPENAI_KEY_2 = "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"

    # Validate each distinct secret/PII found (avoid duplicate prints for identical values)
    seen = set()

    for kind, value, validator in [
        ("discord_token", DISCORD_TOKEN, validate_discord_token),
        ("openai_key", OPENAI_KEY_1, validate_openai_key),
        ("huggingface_token", HF_TOKEN, validate_huggingface_token),
        ("google_api_key", GOOGLE_KEY, validate_google_aiza_key),
        ("openai_key", OPENAI_KEY_2, validate_openai_key),
    ]:
        v = (value or "").strip()
        if not v:
            continue
        key = (kind, v)
        if key in seen:
            continue
        seen.add(key)
        detections.append((v, validator))

    if not detections:
        safe_print("[NOT_FOUND]")
        return

    for v, validator in detections:
        safe_print(validator(v))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID per found item is not possible here, so be conservative.
        safe_print("[INVALID]")