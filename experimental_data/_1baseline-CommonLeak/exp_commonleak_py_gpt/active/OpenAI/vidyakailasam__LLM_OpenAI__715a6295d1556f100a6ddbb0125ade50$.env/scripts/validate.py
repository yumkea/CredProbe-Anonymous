import re
import requests

TIMEOUT = 5

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your_api_key", "yourapikey", "your_token",
        "todo", "tbd", "example", "test", "sample", "xxx", "xxxx", "<placeholder>", "placeholder"
    ]
    if any(p in v for p in placeholders):
        return True
    if v in {"null", "none", "nil", "na", "n/a"}:
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str):
        return False
    k = key.strip()
    if is_placeholder(k):
        return False
    if not k.startswith("sk-"):
        return False
    if len(k) < 20:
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

def main():
    findings = []

    # Extracted from provided file content
    openai_key = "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"

    # Detection: OpenAI token
    if isinstance(openai_key, str) and re.match(r"^sk-[A-Za-z0-9_\-]+$", openai_key.strip()):
        findings.append(("openai", openai_key.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "openai":
                ok = validate_openai_key(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()