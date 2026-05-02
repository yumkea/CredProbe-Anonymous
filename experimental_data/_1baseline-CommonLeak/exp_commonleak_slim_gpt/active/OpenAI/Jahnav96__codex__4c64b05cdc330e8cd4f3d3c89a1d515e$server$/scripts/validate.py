import re
import sys

import requests


def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder", "xxx",
        "redacted", "none", "null"
    ]
    if low in placeholders:
        return True
    if re.fullmatch(r"x{3,}", low):
        return True
    if "your_" in low and ("key" in low or "token" in low or "secret" in low or "password" in low):
        return True
    return False


def validate_openai_key(token: str) -> bool:
    if not token or is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    if len(token) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False


def extract_env_value(line: str):
    m = re.match(r'^\s*([A-Z0-9_]+)\s*=\s*"(.*)"\s*$', line.strip())
    if not m:
        return None, None
    return m.group(1), m.group(2)


def main():
    lines = [
        'OPENAI_API_KEY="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"'
    ]

    findings = []

    for line in lines:
        k, v = extract_env_value(line)
        if k == "OPENAI_API_KEY" and v:
            findings.append(("openai_api_key", v))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "openai_api_key":
                ok = validate_openai_key(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)