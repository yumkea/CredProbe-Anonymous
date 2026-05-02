import base64
import json
import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'")
    lv = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "test", "dummy", "xxx", "xxxx", "none", "null"
    ]
    if lv in placeholders:
        return True
    if re.fullmatch(r"x{3,}", lv):
        return True
    if "your_" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
        return True
    return False

def validate_openai_key(token: str, timeout: float = 5.0) -> str:
    t = (token or "").strip().strip('"').strip("'")
    if not t.startswith("sk-") or len(t) < 20:
        return "[INVALID]"
    if is_placeholder(t):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {t}"},
            timeout=timeout,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    leaked_secret = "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"

    if leaked_secret and leaked_secret.strip().startswith("sk-"):
        findings.append(("openai_api_key", leaked_secret))

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in findings:
        if kind == "openai_api_key":
            sys.stdout.write(validate_openai_key(val) + "\n")
        else:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        sys.exit(0)