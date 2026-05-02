import re
import requests

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if v == "":
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "<placeholder>", "placeholder", "test"
    ]
    if any(p in low for p in placeholders):
        return True
    if re.fullmatch(r"[xX\*]{6,}", v):
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if is_placeholder(key):
        return False
    k = key.strip().strip('"').strip("'").strip()
    if not k.startswith("sk-") or len(k) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {k}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = []

    openai_api_key = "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"
    found.append(("openai_api_key", openai_api_key))

    if not found:
        print("[NOT_FOUND]")
        return

    for _, val in found:
        try:
            ok = validate_openai_key(val)
            print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")