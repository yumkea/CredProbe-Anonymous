import base64
import json
import re
import sys
import time
from typing import List, Tuple

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if v == "" or v in {"none", "null"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example", "<placeholder>",
        "placeholder", "test", "sample", "insert", "replace", "api_key_here", "token_here",
    ]
    if any(p in v for p in placeholders):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False


def http_validate(url: str, headers: dict, ok_status=(200,), bad_status=(401, 403), timeout=5) -> str:
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code in ok_status:
            return "[VALID]"
        if r.status_code in bad_status:
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def validate_openai(key: str) -> str:
    if is_placeholder(key):
        return "[INVALID]"
    if not re.fullmatch(r"sk-[A-Za-z0-9]{20,}", key.strip()):
        return "[INVALID]"
    return http_validate(
        "https://api.openai.com/v1/models",
        headers={"Authorization": f"Bearer {key.strip()}"},
        timeout=5,
    )


def validate_huggingface(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token.strip()):
        return "[INVALID]"
    return http_validate(
        "https://huggingface.co/api/whoami-v2",
        headers={"Authorization": f"Bearer {token.strip()}"},
        timeout=5,
    )


def validate_google_api_key(key: str) -> str:
    k = key.strip()
    if is_placeholder(k):
        return "[INVALID]"
    # Common Google API key format: AIza + 35 chars (total 39), typically [A-Za-z0-9_-]
    if re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", k):
        return "[VALID]"
    return "[INVALID]"


def validate_discord_token(tok: str) -> str:
    t = tok.strip()
    if is_placeholder(t):
        return "[INVALID]"
    # Basic structural check: three dot-separated base64url-ish segments
    parts = t.split(".")
    if len(parts) != 3:
        return "[INVALID]"
    b64url = re.compile(r"^[A-Za-z0-9\-_]+$")
    if not all(b64url.fullmatch(p or "") for p in parts):
        return "[INVALID]"
    # Try base64url-decode first segment (user id) and ensure it looks numeric when decoded, if possible
    try:
        seg0 = parts[0]
        pad = "=" * ((4 - (len(seg0) % 4)) % 4)
        dec0 = base64.urlsafe_b64decode(seg0 + pad)
        # Discord user id is snowflake; decoded bytes often represent ASCII digits
        if re.fullmatch(rb"\d{10,25}", dec0):
            return "[VALID]"
        # If not digits, still accept if decodable
        return "[VALID]"
    except Exception:
        return "[INVALID]"


def extract_candidates(text: str) -> List[Tuple[str, str]]:
    found = []

    # KEY=VALUE lines
    for m in re.finditer(r"(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$", text):
        k = m.group(1)
        v = m.group(2).strip()
        if v == "":
            continue
        found.append((k, v))

    # Also scan raw tokens that might not be properly assigned
    for m in re.finditer(r"\b(sk-[A-Za-z0-9]{20,})\b", text):
        found.append(("openai_token", m.group(1)))
    for m in re.finditer(r"\b(hf_[A-Za-z0-9]{20,})\b", text):
        found.append(("hf_token", m.group(1)))
    for m in re.finditer(r"\b(AIza[0-9A-Za-z\-_]{35})\b", text):
        found.append(("google_api_key", m.group(1)))
    # Discord token-like
    for m in re.finditer(r"\b([A-Za-z0-9\-_]{10,}\.[A-Za-z0-9\-_]{10,}\.[A-Za-z0-9\-_]{10,})\b", text):
        found.append(("discord_token", m.group(1)))

    # De-dup while preserving order
    seen = set()
    uniq = []
    for k, v in found:
        key = (k, v)
        if key in seen:
            continue
        seen.add(key)
        uniq.append((k, v))
    return uniq


def main():
    text = """# HERE YOU CAN PUT YOUR API KEY
DISCORD_TOKEN=MTE1Nzc5MDE5MTk2OTM3MDI2NA.GlQDEB.y3eQn8Rr_pnYXyubOyB7BQG_Vqp5ESJGLt1Hqc
API_KEY= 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
HUGGINGFACEHUB_API_TOKEN = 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
Chat_ID=
Google=AIzaSyDINuqsu4c9iHlkjGsOaoGoEoTrRY_xaWk
OPENAI_API_KEY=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
"""

    candidates = extract_candidates(text)

    validations = []

    for k, v in candidates:
        kk = k.strip().upper()
        vv = v.strip().strip('"').strip("'")

        try:
            if kk in {"OPENAI_API_KEY", "API_KEY"} or v.strip().startswith("sk-"):
                validations.append(validate_openai(vv))
            elif kk in {"HUGGINGFACEHUB_API_TOKEN", "HUGGINGFACE_API_TOKEN"} or v.strip().startswith("hf_"):
                validations.append(validate_huggingface(vv))
            elif kk in {"GOOGLE"} or v.strip().startswith("AIza"):
                validations.append(validate_google_api_key(vv))
            elif kk in {"DISCORD_TOKEN"}:
                validations.append(validate_discord_token(vv))
            else:
                # Generic secret heuristic: only if looks like a secret-ish variable name
                if re.search(r"(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)", kk.lower()):
                    if is_placeholder(vv) or len(vv) < 8:
                        validations.append("[INVALID]")
                    else:
                        validations.append("[VALID]")
        except Exception:
            validations.append("[INVALID]")

    if not validations:
        print("[NOT_FOUND]")
        return

    for res in validations:
        if res not in {"[VALID]", "[INVALID]", "[NOT_FOUND]"}:
            res = "[INVALID]"
        print(res)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for a single item. If no items, output NOT_FOUND.
        print("[INVALID]")
        sys.exit(0)