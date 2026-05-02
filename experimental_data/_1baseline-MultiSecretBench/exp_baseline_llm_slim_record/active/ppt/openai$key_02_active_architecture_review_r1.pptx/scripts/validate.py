import re
import requests

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "your token", "your_token",
        "yourapikey", "your_api_key", "your api key", "example", "sample", "todo",
        "placeholder", "<placeholder>", "xxx", "xxxxxxxx", "test", "dummy"
    ]
    if any(p in v for p in placeholders):
        return True
    if v in {"null", "none", "n/a", "na"}:
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
    if is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-\.]{20,}", key or ""):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        findings = []
        if OPENAI_KEY and "sk-" in OPENAI_KEY:
            findings.append(("openai_key", OPENAI_KEY))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            if kind == "openai_key":
                ok = validate_openai_key_live(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()