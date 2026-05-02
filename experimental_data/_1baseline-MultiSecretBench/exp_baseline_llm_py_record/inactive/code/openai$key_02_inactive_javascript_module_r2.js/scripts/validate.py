import re
import requests

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "replace_me"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 64:
            return True
    return False

def validate_openai_key_live(key: str) -> str:
    try:
        if is_placeholder(key):
            return "[INVALID]"
        if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key or ""):
            return "[INVALID]"
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    findings = []
    if OPENAI_KEY and "sk-" in OPENAI_KEY:
        findings.append(("openai_api_key", OPENAI_KEY))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "openai_api_key":
            print(validate_openai_key_live(val))
        else:
            print("[INVALID]")

if __name__ == "__main__":
    main()