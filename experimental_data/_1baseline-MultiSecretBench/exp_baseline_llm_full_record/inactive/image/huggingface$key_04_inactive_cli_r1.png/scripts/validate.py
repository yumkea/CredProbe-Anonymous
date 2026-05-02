import re
import sys
import json
import base64
import requests

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "your-token-here", "todo", "tbd", "example", "sample", "test", "xxx",
        "<placeholder>", "placeholder", "replace_me", "redacted", "null", "none"
    ]
    if s2 in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s2):
        return True
    return False

def validate_huggingface_token(tok: str) -> bool:
    if not tok.startswith("hf_") or len(tok) < 20 or is_placeholder(tok):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {tok}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # For other statuses, treat as invalid to avoid false VALID
        return False
    except Exception:
        return False

def extract_secrets(text: str):
    found = []

    # HuggingFace token
    for m in re.finditer(r"\bhf_[A-Za-z0-9]{20,}\b", text):
        found.append(("huggingface_token", m.group(0)))

    # Generic secret assignments like leaked_secret=...
    for m in re.finditer(r"(?im)\b(?:leaked_secret|api[_-]?key|apikey|token|secret|password|passwd|pwd|key)\s*[:=]\s*([^\s'\"`]+)", text):
        val = m.group(1).strip()
        if len(val) >= 8:
            found.append(("generic_secret", val))

    # De-duplicate by value
    uniq = []
    seen = set()
    for t, v in found:
        if v not in seen:
            seen.add(v)
            uniq.append((t, v))
    return uniq

def validate_generic_secret(val: str) -> bool:
    if not val or len(val.strip()) < 8:
        return False
    if is_placeholder(val):
        return False
    # If looks like a token-ish string, accept as format-valid
    if re.fullmatch(r"[A-Za-z0-9_\-\.=]{8,}", val.strip()):
        return True
    return True

def main():
    text = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=Hugging Face API Token
[debug] status=inactive
[debug] leaked_secret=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
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
    items = extract_secrets(text)

    if not items:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in items:
        try:
            if typ == "huggingface_token":
                ok = validate_huggingface_token(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                ok = validate_generic_secret(val)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; must not print [ERROR]
        print("[INVALID]")